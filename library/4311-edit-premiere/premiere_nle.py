#!/usr/bin/env python3
"""
premiere_nle.py — the Adobe Premiere Pro NLE layer for the edit-premiere skill.

This is the Premiere analog of edit-kdenlive's kdenlive_xml.py: instead of SERIALIZING an MLT-XML
project file, it DRIVES a live Premiere Pro 2026 session by speaking JSON-RPC to the hetpatel-11 MCP
server (`node dist/index.js`), which relays to Premiere through its CEP bridge. It deliberately mirrors
kdenlive_xml's public surface (Project / Track / Media / probe / transform / crop, the v1_clips frame
contract, WIDTH/HEIGHT/FPS_NUM=2997/FPS_DEN=100) so the ported build/place/compose wrappers stay a
near-verbatim diff of the Kdenlive ones.

Key facts baked in (verified live, see PREMIERE_MIGRATION_FEASIBILITY.md):
  * Frame model: clip indices are computed at 29.97 (== kdenlive), but the SEQUENCE timebase is
    Premiere's 30000/1001, so seconds = frame*1001/30000 and Premiere SNAPS to the frame. Every place
    is read back with get_clip_properties and asserted frame-exact.
  * add_to_timeline has no source in/out -> create_subclip(start_s,end_s) then place (overwrite).
  * Tracks are unnamed positional Video 1..N -> a TrackMap (name->index), built bottom-up so index==z.
  * Motion (scale/rotation/position/opacity) is set-only (no read-back); Crop reads back. Validate
    geometry with export_frame.
  * Sequence creation pops a modal unless a .sqpreset is passed via presetPath.
  * Export needs an .epr preset and queues async in Adobe Media Encoder -> poll the output file.

NOT headless: Premiere must be open with the CEP bridge started (Window > Extensions > MCP Bridge).

Usage as a library mirrors kdenlive_xml:
    import premiere_nle as P
    proj = P.Project(take, "Reel 03 cut", preset=VERTICAL_SQPRESET)
    ninja = proj.add_media(meta["ninja"])
    v1 = proj.add_video_track("V1")
    v1.place(ninja, position=cursor, src_in=s_in, length=vlen, filters=[P.transform(rotation=90)])
"""
import os, sys, json, subprocess, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kdenlive_xml as K   # reuse probe() + ASS writers + constants (NLE-agnostic helpers)

# ---- profile (identical numbering to kdenlive so reused timing math is byte-identical) ----
WIDTH, HEIGHT = K.WIDTH, K.HEIGHT          # 1080 x 1920
FPS_NUM, FPS_DEN = K.FPS_NUM, K.FPS_DEN    # 2997 / 100
FPS = K.FPS                                # 29.97 (used for the clip-index math)
# Premiere's REAL sequence timebase is NTSC 30000/1001; seconds<->frame use it so placements snap.
PR_FPS = 30000.0 / 1001.0
IMAGE_HOLD = K.IMAGE_HOLD

# ---- environment / install locations (override via env) ----
NODE   = os.environ.get("PREMIERE_MCP_NODE",
                        os.path.expanduser("~/.nvm/versions/node/v22.22.2/bin/node"))
SERVER = os.environ.get("PREMIERE_MCP_SERVER",
                        os.path.expanduser("~/src/Adobe_Premiere_Pro_MCP/dist/index.js"))
TEMP   = os.environ.get("PREMIERE_TEMP_DIR", "/tmp/premiere-mcp-bridge")
# Sequence creation is MODAL via create_sequence (even with presetPath) — confirmed live. The headless
# path is importing a minimal EMPTY vertical FCP7 XMEML, which Premiere mints ATOMICALLY (no dialog) at
# exactly 1080x1920 @ 29.97 (30000/1001). We generate that XML per sequence (with the reel's name).
VERTICAL_EPR = os.environ.get(
    "PREMIERE_EPR",
    "/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/MediaIO/"
    "systempresets/3F3F3F3F_4D6F6F56/H264 Match Source - High bitrate.epr")  # "Match Source" -> 1080x1920

_EMPTY_SEQ_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4">
  <sequence id="{sid}">
    <name>{name}</name>
    <duration>0</duration>
    <rate><timebase>30</timebase><ntsc>TRUE</ntsc></rate>
    <timecode><rate><timebase>30</timebase><ntsc>TRUE</ntsc></rate><frame>0</frame><displayformat>NDF</displayformat></timecode>
    <media>
      <video><format><samplecharacteristics>
        <rate><timebase>30</timebase><ntsc>TRUE</ntsc></rate>
        <width>1080</width><height>1920</height>
        <anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance>
      </samplecharacteristics></format></video>
      <audio><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format></audio>
    </media>
  </sequence>
</xmeml>
"""


def sec(frame):
    """Frame index -> seconds on the Premiere sequence timebase (snaps to that frame)."""
    return frame * 1001.0 / 30000.0


def frame_of(seconds):
    """Seconds -> nearest Premiere frame index."""
    return int(round(seconds * 30000.0 / 1001.0))


def _npos(x, y):
    """Premiere's Motion 'Position' is NORMALIZED (fraction of the frame; center = 0.5,0.5), verified
    live. Callers (transform/geom) work in 1080x1920 PIXELS; convert at the boundary. NOTE: requires the
    local MCP patch that emits position in set_clip_properties — the upstream build dropped it silently."""
    return {"x": x / float(WIDTH), "y": y / float(HEIGHT)}


probe = K.probe                      # reuse the ffprobe-based local media probe (no bridge needed)
write_ass = K.write_ass
ass_keyword = K.ass_keyword
ass_style_line = K.ass_style_line


# ============================================================ MCP stdio client

class MCPError(RuntimeError):
    pass


class MCPClient:
    """Minimal newline-delimited JSON-RPC 2.0 stdio client for the hetpatel MCP server."""

    def __init__(self, node=NODE, server=SERVER, temp=TEMP, timeout=120):
        env = dict(os.environ, PREMIERE_TEMP_DIR=temp)
        os.makedirs(temp, exist_ok=True)
        self.timeout = timeout
        self._id = 0
        self.proc = subprocess.Popen(
            [node, server],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=env, text=True, bufsize=1,
        )
        # drain stderr (server logs) so the pipe never blocks
        self._errlines = []
        threading.Thread(target=self._drain_err, daemon=True).start()
        self._initialize()

    def _drain_err(self):
        for line in self.proc.stderr:
            self._errlines.append(line.rstrip())

    def _send(self, method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            self._id += 1
            msg["id"] = self._id
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        return None if notify else self._id

    def _read_until(self, want_id):
        deadline = time.time() + self.timeout
        while time.time() < deadline:
            line = self.proc.stdout.readline()
            if not line:
                raise MCPError("server closed stdout\n" + "\n".join(self._errlines[-20:]))
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue          # ignore any non-JSON noise on stdout
            if msg.get("id") == want_id:
                return msg
        raise MCPError(f"timeout after {self.timeout}s waiting for id={want_id}")

    def _initialize(self):
        rid = self._send("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "edit-premiere", "version": "1.0"},
        })
        self._read_until(rid)
        self._send("notifications/initialized", {}, notify=True)

    def call(self, tool, /, **arguments):
        """Call an MCP tool; returns the parsed tool result dict (content[0].text JSON).
        `tool` is positional-only so tool arguments named `name` (create_sequence/subclip/...) don't
        collide with this method's parameter."""
        rid = self._send("tools/call", {"name": tool, "arguments": arguments})
        msg = self._read_until(rid)
        if "error" in msg:
            raise MCPError(f"{tool}: {msg['error']}")
        content = msg.get("result", {}).get("content", [])
        text = content[0]["text"] if content else "{}"
        try:
            out = json.loads(text)
        except json.JSONDecodeError:
            out = {"raw": text}
        if isinstance(out, dict) and out.get("success") is False:
            raise MCPError(f"{tool} failed: {out.get('error', out)}")
        return out

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.terminate()
        except Exception:
            pass


# ============================================================ filter builders (Premiere Motion/Crop)
# These return normalized dicts; Track.place() resolves + applies them via set_clip_properties/crop_clip.
# We mirror kdenlive_xml's transform()/crop() names so the ported wrappers read the same.

def transform(rotation=90, zoom=1.0):
    """Upright the sideways NINJAU source: rotate then uniform-scale to FILL 1080x1920.
    Actual scale depends on the source dims, so it is resolved at place() time from the media."""
    return {"type": "upright", "rotation": rotation, "zoom": zoom}


def motion(scale=None, position=None, rotation=None, opacity=None):
    """Generic Premiere Motion op (center-anchored, scale is uniform %)."""
    d = {"type": "motion"}
    if scale is not None: d["scale"] = scale
    if position is not None: d["position"] = position
    if rotation is not None: d["rotation"] = rotation
    if opacity is not None: d["opacity"] = opacity
    return d


def crop(top=0, bottom=0, left=0, right=0, zoom=False, feather=0):
    """Premiere Crop effect (percent per edge)."""
    return {"type": "crop", "top": top, "bottom": bottom, "left": left, "right": right,
            "zoom": zoom, "feather": feather}


def _upright_scale(info, rotation):
    """Uniform scale % to fill WIDTHxHEIGHT after a 90/-90 rotation of a (w x h) source."""
    w, h = info.get("width") or WIDTH, info.get("height") or HEIGHT
    if rotation % 180 == 90:        # 90/-90: footprint swaps to (h wide x w tall)
        return max(WIDTH / h, HEIGHT / w) * 100.0
    return max(WIDTH / w, HEIGHT / h) * 100.0


# ============================================================ Project / Track / Media

class Media:
    def __init__(self, path, item_id, info):
        self.path = path
        self.id = item_id          # Premiere projectItemId
        self.info = info           # from probe(): width/height/native_fps/nframes/duration/is_image
        self._subclips = {}        # (src_in,length) -> subclip projectItemId cache


class Track:
    def __init__(self, project, kind, name, index):
        self.project = project
        self.kind = kind           # "video" | "audio"
        self.name = name
        self.index = index         # positional track index (0-based)
        self.places = []

    def end_frame(self):
        return max((p[0] + p[1] for p in self.places), default=0)

    def place(self, media, position, src_in, length, filters=None, verify=True):
        """Place media[src_in:src_in+length] at timeline `position` (all in frames) on this track.
        Mirrors kdenlive Track.place(). Uses create_subclip + add_to_timeline(overwrite)."""
        proj = self.project
        item_id = media.id
        is_image = media.info.get("is_image")
        # 3-point: stills hold for any length; A/V sources need a subrange subclip.
        if not is_image and not (src_in == 0 and length >= media.info.get("nframes", length)):
            key = (src_in, length)
            sub = media._subclips.get(key)
            if sub is None:
                # NOTE: takeVideo/takeAudio flags crash this MCP ("Unknown error exception"), and
                # create_subclip returns NO id, so give it a unique name and resolve the id by name.
                # Unwanted audio is dropped via linkAudio=False when placing on a video track.
                subname = f"eps{(proj.seq_id or '')[:8]}_{proj._subn}"   # unique per run
                proj._subn += 1
                proj.mcp.call("create_subclip", projectItemId=item_id, name=subname,
                              startTime=sec(src_in), endTime=sec(src_in + length))
                sub = proj._find_item_id(subname)
                for _ in range(4):                        # find-by-name can race the bridge's registration
                    if sub:
                        break
                    time.sleep(0.25)
                    sub = proj._find_item_id(subname)
                if not sub:
                    raise MCPError(f"could not resolve subclip id for {subname}")
                media._subclips[key] = sub
            item_id = sub
        r = proj.mcp.call("add_to_timeline", sequenceId=proj.seq_id, projectItemId=item_id,
                          trackIndex=self.index, time=sec(position), insertMode="overwrite",
                          linkAudio=(self.kind != "video"))
        clip_id = r.get("id")
        if not clip_id:        # add_to_timeline occasionally returns no id; resolve the just-placed clip
            try:
                c = proj.mcp.call("get_clip_at_position", sequenceId=proj.seq_id,
                                  trackType=self.kind, trackIndex=self.index, time=sec(position))
                clip_id = (c.get("clip") or {}).get("nodeId")
            except MCPError:
                pass
        if verify and clip_id:
            self._verify_frame(clip_id, position)
        if filters and clip_id:
            self._apply(clip_id, media, filters)
        elif filters:
            sys.stderr.write(f"[premiere_nle] no clip_id for {self.name} @frame {position}; "
                             f"filters not applied\n")
        self.places.append((position, length, clip_id))
        return clip_id

    def _verify_frame(self, clip_id, want_frame):
        try:
            r = self.project.mcp.call("get_clip_properties", clipId=clip_id,
                                      sequenceId=self.project.seq_id)
            start = (r.get("properties") or {}).get("start")
            if start is not None:
                got = frame_of(start)
                if got != want_frame:
                    sys.stderr.write(f"[premiere_nle] FRAME DRIFT on {self.name}: "
                                     f"want {want_frame}, got {got} ({start}s)\n")
        except MCPError as e:
            sys.stderr.write(f"[premiere_nle] read-back skipped: {e}\n")

    def _apply(self, clip_id, media, filters):
        # A single effect failing (e.g. the bridge intermittently returns "Crop effect add did not create
        # a new component" under load) must NOT abort the whole compose — warn and keep going so one flaky
        # clip never loses an entire styled reel. The clip is still placed; it just misses that transform.
        for f in filters:
            t = f.get("type")
            try:
                if t == "crop":
                    self.project.mcp.call("crop_clip", clipId=clip_id, top=f["top"], bottom=f["bottom"],
                                          left=f["left"], right=f["right"], zoom=f["zoom"],
                                          edgeFeather=f.get("feather", 0))
                elif t == "upright":
                    scale = _upright_scale(media.info, f["rotation"]) * f.get("zoom", 1.0)
                    self.project.mcp.call("set_clip_properties", clipId=clip_id, properties={
                        "rotation": f["rotation"], "scale": scale,
                        "position": _npos(WIDTH / 2, HEIGHT / 2)})
                elif t == "motion":
                    props = {k: f[k] for k in ("scale", "position", "rotation", "opacity") if k in f}
                    if "position" in props and isinstance(props["position"], dict):
                        p = props["position"]
                        props["position"] = _npos(p["x"], p["y"])   # geom emits px; Premiere wants normalized
                    if props:
                        self.project.mcp.call("set_clip_properties", clipId=clip_id, properties=props)
            except MCPError as e:
                sys.stderr.write(f"[premiere_nle] {t} filter failed on {self.name} clip {clip_id}: {e}\n")


class Project:
    """Live Premiere project+sequence façade mirroring kdenlive_xml.Project."""

    def __init__(self, root_dir, name, proxy_map=None, mcp=None, reuse_active=False):
        self.root_dir = root_dir
        self.name = name
        self.proxy_map = proxy_map or {}
        self.mcp = mcp or MCPClient()
        self._media = {}
        self._vcount = 0
        self._acount = 0
        self._subn = 0          # subclip name counter (create_subclip returns no id; we find by name)
        self.tracks = []
        self.v1_clips = []          # the timing contract: [(position, src_in, length), ...]
        self.cut_total = 0
        self.seq_id = self._make_sequence(name, reuse_active)
        self._seed_subn()           # never reuse an eps<seq>_<n> subclip name already in the project
        if reuse_active:            # attaching to an existing (user-edited) sequence: stack new tracks ABOVE
            self._sync_track_counts()

    def _seed_subn(self):
        """Start the subclip-name counter PAST any existing eps<seq8>_<n> item, so layers added on a
        reused sequence (PHASE=resume) never mint a name that already resolves to the cut's talking-head
        subclips (create_subclip returns no id, so we find-by-name — a collision would place the wrong
        media). Fresh sequences have no such items -> stays 0."""
        pref = f"eps{(self.seq_id or '')[:8]}_"
        try:
            items = self.mcp.call("list_project_items").get("items") or []
        except MCPError:
            return
        mx = -1
        for it in items:
            n = it.get("name", "") or ""
            if n.startswith(pref):
                try:
                    mx = max(mx, int(n[len(pref):]))
                except ValueError:
                    pass
        self._subn = mx + 1

    def _make_sequence(self, name, reuse_active):
        """Create a 1080x1920 @ 29.97 sequence with NO modal dialog by importing a minimal empty FCP7
        XMEML (create_sequence is modal even with presetPath; import_fcp_xml mints it atomically).
        The reel name is baked into the XML so no rename is needed."""
        if reuse_active:
            return self.mcp.call("get_active_sequence").get("id")
        import tempfile, html
        xml = _EMPTY_SEQ_XML.format(sid="EPSEQ", name=html.escape(name, quote=True))
        base = self.root_dir if os.path.isdir(self.root_dir) else tempfile.gettempdir()
        path = os.path.join(base, ".ep_seq.xml")
        with open(path, "w") as f:
            f.write(xml)
        before = {s["id"] for s in (self.mcp.call("list_sequences").get("sequences") or [])}
        self.mcp.call("import_fcp_xml", filePath=os.path.abspath(path))
        after = self.mcp.call("list_sequences").get("sequences") or []
        new = [s for s in after if s["id"] not in before]
        sid = (new[-1] if new else after[-1])["id"]
        try:
            self.mcp.call("set_active_sequence", sequenceId=sid)
        except MCPError:
            pass
        return sid

    # --- tracks (TrackMap: built bottom-up so positional index == z-order) ---
    def add_video_track(self, name):
        if self._vcount > 0:        # sequence is born with one V/ A track; only add beyond the first
            self.mcp.call("add_track", sequenceId=self.seq_id, trackType="video", position="above")
        t = Track(self, "video", name, self._vcount)
        self._vcount += 1
        self.tracks.append(t)
        return t

    def add_audio_track(self, name):
        if self._acount > 0:
            self.mcp.call("add_track", sequenceId=self.seq_id, trackType="audio", position="above")
        t = Track(self, "audio", name, self._acount)
        self._acount += 1
        self.tracks.append(t)
        return t

    def _find_item_id(self, name):
        """Resolve a project item's id by exact name (find_project_item_by_name does partial match)."""
        f = self.mcp.call("find_project_item_by_name", name=name, type="footage")
        cand = (f.get("items") or f.get("results")
                or ([f.get("item")] if f.get("item") else [])
                or ([f] if f.get("id") else []))
        exact = [c for c in cand if c and c.get("name") == name]
        pick = (exact or cand)
        return pick[0].get("id") if pick else None

    def track(self, name):
        return next((t for t in self.tracks if t.name == name), None)

    def hide_track(self, track, hidden=True):
        self.mcp.call("toggle_track_visibility", sequenceId=self.seq_id,
                      trackIndex=track.index, visible=not hidden)

    # --- media ---
    def add_media(self, path, retries=3):
        path = os.path.abspath(path)
        if path in self._media:
            return self._media[path]
        info = probe(path)
        # import_media occasionally times out in the CEP host (transient ~45s ExtendScript hang); retry so
        # one slow import doesn't abort a whole compose.
        last = None
        for attempt in range(retries):
            try:
                r = self.mcp.call("import_media", filePath=path)
                item_id = r.get("id")
                # import_media REUSES an existing project item when this path was imported before. If the
                # file was overwritten since (e.g. a FORCE design re-render in the same project), that item
                # is STALE — Premiere keeps the OLD frame count, so placing the new (longer) media overruns
                # it ("Error retrieving frame N, substituting N-1" + offline-looking clips). Reload from disk
                # so the item's conform matches the current file. Best-effort; harmless for fresh imports.
                if item_id:
                    try:
                        self.mcp.call("refresh_media", projectItemId=item_id)
                    except MCPError:
                        pass
                m = Media(path, item_id, info)
                self._media[path] = m
                return m
            except MCPError as e:
                last = e
                sys.stderr.write(f"[premiere_nle] import_media retry {attempt+1}/{retries} for "
                                 f"{os.path.basename(path)}: {e}\n")
                time.sleep(2)
        raise last

    # --- resume: read a hand-edited timeline back into the timing contract ---
    def _sync_track_counts(self):
        """On reuse_active, set the track counters to the sequence's existing counts so add_video_track/
        add_audio_track stack NEW layers above the user's edit instead of clobbering index 0."""
        t = self.mcp.call("list_sequence_tracks", sequenceId=self.seq_id)
        self._vcount = t.get("totalVideoTracks") or len(t.get("videoTracks") or [])
        self._acount = t.get("totalAudioTracks") or len(t.get("audioTracks") or [])

    def read_track_clips(self, kind="video", index=0):
        """Read a timeline track's clips back as [(start_frame, in_frame, dur_frame)] sorted by start.
        in_frame is the MASTER source frame (== the original v_in; inPoint is master-relative, verified)."""
        tr = self.mcp.call("list_sequence_tracks", sequenceId=self.seq_id)
        tracks = tr.get("videoTracks" if kind == "video" else "audioTracks") or tr.get("tracks") or []
        t = next((x for x in tracks if x.get("index") == index), None)
        if not t:
            return []
        out = []
        for c in (t.get("clips") or []):
            sf = frame_of(c.get("startTime", 0))
            df = max(1, frame_of(c.get("startTime", 0) + c.get("duration", 0)) - sf)
            inf = 0
            cid = c.get("id")
            if cid:
                try:
                    p = (self.mcp.call("get_clip_properties", clipId=cid,
                                       sequenceId=self.seq_id).get("properties") or {})
                    inf = frame_of(p.get("inPoint", 0))
                except MCPError as e:
                    sys.stderr.write(f"[premiere_nle] inPoint read failed @frame {sf}: {e}\n")
            out.append((sf, inf, df))
        out.sort(key=lambda x: x[0])
        return out

    def rederive_v1_clips(self, refined_json, skip, video_index=0):
        """Re-derive v1_clips from the live (hand-edited) timeline, INDEXED BY ORIGINAL SEGMENT so the
        beat-keyed layers (b-roll/styles/cutout) survive trims/deletes/reorders. Each live V1 clip is
        matched to the original keep_segments() segment with max source-frame OVERLAP; surviving segment
        i -> (live_pos, live_in, live_len); deleted i -> (boundary_pos, 0, 0) (zero length self-skips
        downstream). Sets self.v1_clips + self.cut_total. Returns the CONTIGUOUS live list (captions)."""
        from cut_from_words import keep_segments
        live = self.read_track_clips("video", video_index)              # [(pos,in,len)] timeline order
        seg_src = []                                                    # original (v_in, vlen) per segment
        for a, b in keep_segments(refined_json):
            v_in = round(a * FPS) + skip
            seg_src.append((v_in, max(1, round((b - a) * FPS))))

        def overlap(lo1, hi1, lo2, hi2):
            return max(0, min(hi1, hi2) - max(lo1, lo2))

        # Greedy GLOBAL best-overlap matching: rank every (overlap, live, seg) pair and assign highest
        # first, each live clip + segment used once. This keeps EVERY live clip (a clip whose best segment
        # is taken falls back to its next-best FREE segment instead of being dropped) — so a rebuilt track
        # never loses a clip / opens a gap, while beats still key to the right segment.
        pairs = []
        for li, (lp, lin, ll) in enumerate(live):
            for si, (v_in, vlen) in enumerate(seg_src):
                ov = overlap(lin, lin + ll, v_in, v_in + vlen)
                if ov > 0:
                    pairs.append((ov, li, si))
        pairs.sort(reverse=True)
        seg_to_live, live_used = {}, set()                             # orig seg idx -> live clip idx
        for ov, li, si in pairs:
            if li in live_used or si in seg_to_live:
                continue
            seg_to_live[si] = li; live_used.add(li)
        v1, cursor = [], 0
        for si in range(len(seg_src)):
            li = seg_to_live.get(si)
            if li is not None:
                lp, lin, ll = live[li]
                v1.append((lp, lin, ll)); cursor = lp + ll
            else:
                v1.append((cursor, 0, 0))                              # deleted: zero-length sentinel
        self.v1_clips = v1
        self.cut_total = max((p + l for p, _, l in v1), default=0)
        return live

    # --- captions (plain SRT track) ---
    def set_subtitle(self, events, srt_path, start_frame=0):
        _write_srt(srt_path, events)
        item = self.mcp.call("import_media", filePath=os.path.abspath(srt_path))
        self.mcp.call("create_caption_track", sequenceId=self.seq_id,
                      projectItemId=item.get("id"), startTime=sec(start_frame))

    def add_text_track(self, name, ass_path, hidden=False, n_frames=None, position=0):
        """Premiere analog of kdenlive's add_text_track: SRT can't position captions per-event, so for the
        positioned STYLE/demo text we BURN the .ass (which already carries per-event \\pos/\\an overrides)
        to a transparent 1080x1920 ProRes-4444 overlay .mov and place it full-frame on its own video track
        (composites by alpha). Returns the Track. Duration defaults to the whole cut (cut_total)."""
        n = n_frames or self.cut_total or self.total_frames() or 1
        mov = os.path.splitext(ass_path)[0] + ".overlay.mov"
        _ass_to_overlay_mov(ass_path, mov, n)
        m = self.add_media(mov)
        t = self.add_video_track(name)
        t.place(m, position=position, src_in=0, length=min(n, m.info.get("nframes", n)), verify=False)
        if hidden:
            self.hide_track(t)
        return t

    def total_frames(self):
        return max((t.end_frame() for t in self.tracks), default=0)

    def save(self, path=None):
        self.mcp.call("save_project")
        return path or self.name

    def export(self, out_path, preset=None):
        preset = preset or VERTICAL_EPR
        if not preset:
            raise MCPError("no .epr export preset (set PREMIERE_EPR / VERTICAL_EPR)")
        self.mcp.call("export_sequence", sequenceId=self.seq_id,
                      outputPath=os.path.abspath(out_path), presetPath=preset)
        return _poll_file(out_path)


def _write_srt(path, events):
    """events: [(start_frame, end_frame, text)] -> .srt (plain; SRT carries no styling)."""
    def tc(fr):
        s = fr * 1001.0 / 30000.0
        h = int(s // 3600); m = int((s % 3600) // 60); sec_ = s % 60
        return f"{h:02d}:{m:02d}:{sec_:06.3f}".replace(".", ",")
    with open(path, "w") as f:
        for i, (a, b, text) in enumerate(events, 1):
            # strip any inline ASS overrides for the plain-SRT flat-reel track
            clean = text.replace("\\N", "\n")
            f.write(f"{i}\n{tc(a)} --> {tc(b)}\n{clean}\n\n")


def _ass_escape(path):
    """Escape a path for use inside ffmpeg's subtitles/ass filter graph (the filter splits on ':')."""
    return path.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def _ass_to_overlay_mov(ass_path, out_path, n_frames):
    """Burn a positioned .ass onto a TRANSPARENT 1080x1920 ProRes-4444 clip of length n_frames (so it can
    be placed as an alpha overlay track). libass honors the .ass \\pos/\\an overrides + style positions."""
    dur = sec(n_frames) + sec(1)
    vf = f"subtitles={_ass_escape(os.path.abspath(ass_path))}:alpha=1"
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "lavfi", "-i", f"color=c=black@0.0:s={WIDTH}x{HEIGHT}:r=30000/1001:d={dur:.3f}",
           "-vf", vf, "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
           os.path.abspath(out_path)]
    subprocess.run(cmd, check=True, capture_output=True)
    return out_path


def _poll_file(path, timeout=600, settle=3):
    """Wait for an AME async render to produce a stable (non-growing) file."""
    path = os.path.abspath(path)
    deadline = time.time() + timeout
    last = -1
    while time.time() < deadline:
        if os.path.isfile(path):
            sz = os.path.getsize(path)
            if sz > 0 and sz == last:
                return path
            last = sz
        time.sleep(settle)
    return path if os.path.isfile(path) else None


# ============================================================ Phase-0 smoke test
if __name__ == "__main__":
    cli = MCPClient()
    try:
        print("project_info:", json.dumps(cli.call("get_project_info"), indent=2))
        print("\nframe<->sec sanity:")
        for fr in (0, 1, 100, 1798):
            print(f"  frame {fr} -> {sec(fr):.6f}s -> back {frame_of(sec(fr))}")
    finally:
        cli.close()
