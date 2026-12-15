#!/usr/bin/env python3
"""
kdenlive_xml.py — the builder library for Kdenlive 26.04 project files (.kdenlive = MLT XML).

This is the linchpin of the edit-kdenlive skill: every stage (build / cut / captions / b-roll /
subject cutout) constructs a Project here and serializes ONE coherent .kdenlive that opens natively
in Kdenlive and renders headlessly in the bundled `melt`.

Schema mirrors a real Kdenlive 26.04.2 project (the modern "sequence" model):
  * custom inline <profile> (1080x1920, 29.97 = the NINJAU source fps, so no frame conversion)
  * producer0 = black background track
  * each timeline track = TWO <playlist> + one <tractor>  (clips go on the first playlist)
  * a "sequence" <tractor> (uuid) that lists every track and a per-track compositing transition
    (audio -> mlt_service "mix"; video -> "qtblend" a_track=0 b_track=N compositing=0)
  * bin media as <chain>; each placed clip is a per-track <chain> COPY with set.test_audio/
    set.test_image disabling the unwanted stream, referenced by an <entry> carrying kdenlive:id
  * clip effects (the Transform) = <filter mlt_service="qtblend"> children of the <entry>
  * subtitles = a sidecar <project>.kdenlive.ass + subtitlesList on the sequence tractor + an
    avfilter.subtitles filter on it
  * a <playlist id="main_bin"> (docproperties + bin entries) and a final projectTractor

in/out are emitted as INTEGER FRAMES in profile time (1 frame == 1/29.97 s) — exact and gap-free,
and avoids 29.97 drop-frame timecode ambiguity.

WRITE side is complete. The READ/patch side (load an existing .kdenlive for edit-back) lives in
kdl_edit.py and reuses the constants here.
"""
import os, sys, json, subprocess, uuid as _uuid
import xml.etree.ElementTree as ET

# ---- profile (vertical, 29.97 to match the NINJAU source) ----
# NOTE: we declare 2997/100, NOT the true NTSC 30000/1001. Kdenlive's hasValidFps() does
# qFuzzyCompare(fps, 29.97), and 30000/1001 = 29.97003 fails that (tolerance ~3e-11), which pops the
# scary "non standard framerate ... misplaced clips" dialog whenever the profile isn't pre-registered.
# 2997/100 == 29.97 exactly -> passes -> no warning. It conforms the 30000/1001 source by 0.0001%
# (~0.005 frame over a 60s reel) — imperceptible, and far less than the 29.97->24 conform DaVinci used.
WIDTH, HEIGHT = 1080, 1920
FPS_NUM, FPS_DEN = 2997, 100
FPS = FPS_NUM / FPS_DEN
MLT_VERSION = "7.39.0"
FFPROBE = os.environ.get("KDENLIVE_FFPROBE", "ffprobe")
IMAGE_HOLD = 90000          # frames a still image is held for (~50 min) so it can span any slot


def uuid_braced():
    return "{%s}" % _uuid.uuid4()


def probe(path):
    """ffprobe a media file -> {has_video, has_audio, width, height, native_fps, nframes, duration}.
    nframes is the clip length in PROFILE frames (round(duration*FPS)) so every producer/entry uses
    one consistent timebase regardless of the source's own fps (MLT conforms on playback)."""
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path]
    ).decode()
    d = json.loads(out)
    streams = d.get("streams", [])
    vs = [s for s in streams if s.get("codec_type") == "video"
          and not s.get("disposition", {}).get("attached_pic")]
    aus = [s for s in streams if s.get("codec_type") == "audio"]
    dur = float(d.get("format", {}).get("duration") or 0.0)
    w = h = 0
    native_fps = FPS
    if vs:
        w = int(vs[0].get("width") or 0)
        h = int(vs[0].get("height") or 0)
        rfr = vs[0].get("r_frame_rate", "0/1")
        try:
            n, dd = rfr.split("/")
            native_fps = (float(n) / float(dd)) if float(dd) else FPS
        except Exception:
            native_fps = FPS
        if not dur:
            ds = vs[0].get("duration")
            dur = float(ds) if ds else 0.0
    elif aus and not dur:
        ds = aus[0].get("duration")
        dur = float(ds) if ds else 0.0
    # a still image (video stream, no duration, no audio) is HELD: give it a large frame count so a
    # timeline entry can span any slot length and a live avfilter.crop applies per output frame.
    is_image = bool(vs) and not aus and not dur
    if is_image:
        nframes = IMAGE_HOLD
    else:
        nframes = max(1, round(dur * FPS)) if dur else 1
    return {"has_video": bool(vs), "has_audio": bool(aus), "width": w, "height": h,
            "native_fps": native_fps, "nframes": nframes, "duration": dur, "is_image": is_image}


# ---- effects -----------------------------------------------------------------

class Filter:
    """A clip-level MLT filter (effect). props is a list of (name, value) preserving order."""
    def __init__(self, service, props, kdenlive_id=None):
        self.service = service
        self.props = list(props)
        self.kdenlive_id = kdenlive_id or service


def rect_for_zoom(zoom=1.0):
    """qtblend destination rect 'x y w h opacity' that, after a 90deg center rotation, makes a
    landscape 3840x2160 source exactly fill the 1080x1920 frame. zoom>1 = punch-in.
    Verified by melt render: zoom 1 -> '-420 420 1920 1080 1' renders upright + full-frame."""
    w = 1920.0 * zoom
    h = 1080.0 * zoom
    x = WIDTH / 2.0 - w / 2.0
    y = HEIGHT / 2.0 - h / 2.0
    return f"{round(x)} {round(y)} {round(w)} {round(h)} 1"


def transform(rotation=90, zoom=1.0):
    """The Transform effect that rotates the sideways footage upright and scales it to fill."""
    return Filter("qtblend", [
        ("rect", "0=" + rect_for_zoom(zoom)),
        ("rotation", "0=%s" % rotation),
        ("compositing", "0"),
        ("distort", "0"),
        ("rotate_center", "1"),
        ("kdenlive:collapsed", "1"),
        ("disable", "0"),
    ], kdenlive_id="qtblend")


def crop(av_w, av_h, av_x, av_y):
    """avfilter.crop — a REAL pixel crop: the output frame becomes av_w x av_h. Used BEFORE a qtblend
    placement to cover-crop a source down to a slot's aspect ratio (max-area, centered + a tunable
    vertical offset for face framing); the cropped image is then scaled/positioned into the slot by
    qtblend_rect. Params are FFmpeg crop expressions — we pass integer pixels. Stays live/tweakable in
    Kdenlive (it shows up as the Crop effect)."""
    return Filter("avfilter.crop", [
        ("av.w", str(av_w)), ("av.h", str(av_h)),
        ("av.x", str(av_x)), ("av.y", str(av_y)),
        ("kdenlive:collapsed", "1"),
        ("disable", "0"),
    ], kdenlive_id="avfilter.crop")


def qtcrop(slot, color="#00000000"):
    """qtcrop MASKS the frame to the slot rectangle, padding OUTSIDE with `color` (default transparent)
    while KEEPING the full 1080x1920 frame size. Used after a cover qtblend (which overflows the slot)
    to clip the overflow to the slot — both operate in fixed profile coords, so unlike avfilter.crop it
    never changes the frame size (which would make a following qtblend's rect go relative to the crop)."""
    sx, sy, sw, sh = slot
    return Filter("qtcrop", [
        ("rect", "%d %d %d %d" % (sx, sy, sw, sh)),
        ("color", color),
        ("kdenlive:collapsed", "1"),
        ("disable", "0"),
    ], kdenlive_id="qtcrop")


def qtblend_rect(rect, rotation=0, distort=True):
    """A qtblend CLIP filter that scales+positions the (already-cropped) source into 'rect' = the
    string 'x y w h opacity'. The area OUTSIDE the rect stays transparent, so lower tracks composite
    through — this is how the style bands tile/overlay. distort=True forces an exact fill of the rect
    (apply after a matching-aspect cover-crop so the sub-pixel stretch is invisible and panels leave no
    seam). rotation!=0 rotates the source about the rect center (rotate_center=1)."""
    return Filter("qtblend", [
        ("rect", "0=" + rect),
        ("rotation", "0=%s" % rotation),
        ("compositing", "0"),
        ("distort", "1" if distort else "0"),
        ("rotate_center", "1" if rotation else "0"),
        ("kdenlive:collapsed", "1"),
        ("disable", "0"),
    ], kdenlive_id="qtblend")


# ---- model -------------------------------------------------------------------

class Media:
    """A bin clip (one per distinct source file)."""
    def __init__(self, path, kdid, info):
        self.path = os.path.abspath(path)
        self.kdid = kdid
        self.info = info
        self.control_uuid = uuid_braced()
        self.master_chain_id = None          # assigned at serialize
        self.proxy = None                    # low-res editing stand-in (set from Project.proxy_map)


class _Place:
    __slots__ = ("media", "position", "src_in", "length", "filters")
    def __init__(self, media, position, src_in, length, filters):
        self.media = media
        self.position = int(position)
        self.src_in = int(src_in)
        self.length = int(length)             # profile frames
        self.filters = filters or []


class Track:
    def __init__(self, kind, name):
        self.kind = kind                      # "video" | "audio"
        self.name = name
        self.places = []
        self.hidden = False                   # video track hidden by default (hide="both"); 1-toggle in Kdenlive
        self.is_text = False                  # text track: burns a subtitle .ass onto a transparent clip
        self.text_ass = None
        self.text_total = 0

    def place(self, media, position, src_in, length, filters=None):
        if length <= 0:
            return
        self.places.append(_Place(media, position, src_in, length, filters))

    def end_frame(self):
        return max((p.position + p.length for p in self.places), default=0)


class Subtitle:
    def __init__(self, events, style=None, name="Subtitles"):
        # events: list of (start_frame, end_frame, text)
        self.events = events
        self.style = style
        self.name = name


class Project:
    def __init__(self, root_dir, name, proxy_map=None):
        self.root = os.path.abspath(root_dir)
        self.name = name
        self.audio_tracks = []
        self.video_tracks = []
        self._media = {}                      # path -> Media
        self._next_kdid = 4                   # 2=Sequences folder, 3=sequence clip
        self.seq_uuid = uuid_braced()
        self.document_id = str(abs(hash(name)) % 10_000_000_000)
        self.subtitle = None
        self._transparent = None              # (kdenlive:id, out) for the text-track transparent clip
        # {original_abspath: proxy_abspath} -> edit off low-res stand-ins; export swaps back to originals
        self.proxy_map = {os.path.abspath(k): v for k, v in (proxy_map or {}).items()}

    # tracks are added bottom->top within each kind; audio sit below video in the sequence
    def add_audio_track(self, name):
        t = Track("audio", name); self.audio_tracks.append(t); return t

    def add_video_track(self, name):
        t = Track("video", name); self.video_tracks.append(t); return t

    def add_text_track(self, name, ass_path, hidden=False):
        """A video track that BURNS a per-style subtitle (.ass) onto a transparent clip spanning the
        reel, so the text composites on top and shows/hides WITH the track. Each style band gets one
        (positioned per styles.STYLE_TEXT), unlike the single global sequence subtitle."""
        t = Track("video", name)
        t.is_text = True
        t.text_ass = os.path.abspath(ass_path)
        t.hidden = hidden
        self.video_tracks.append(t)
        return t

    def add_media(self, path):
        ap = os.path.abspath(path)
        if ap not in self._media:
            m = Media(ap, self._next_kdid, probe(ap))
            px = self.proxy_map.get(ap)
            if px and os.path.isfile(px):
                m.proxy = os.path.abspath(px)
            self._media[ap] = m
            self._next_kdid += 1
        return self._media[ap]

    def uses_proxy(self):
        return any(m.proxy for m in self._media.values())

    def set_subtitle(self, events, style=None):
        self.subtitle = Subtitle(events, style)

    # ---- serialization -------------------------------------------------------

    def _tracks_in_order(self):
        return self.audio_tracks + self.video_tracks      # seq indices 1..N (0 = black)

    def total_frames(self):
        return max((t.end_frame() for t in self._tracks_in_order()), default=1) or 1

    def to_xml(self):
        ids = _IdGen()
        mlt = ET.Element("mlt", {
            "LC_NUMERIC": "C", "producer": "main_bin", "root": self.root, "version": MLT_VERSION})
        # profile
        ET.SubElement(mlt, "profile", {
            "description": "%dx%d 29.97fps" % (WIDTH, HEIGHT),
            "width": str(WIDTH), "height": str(HEIGHT),
            "frame_rate_num": str(FPS_NUM), "frame_rate_den": str(FPS_DEN),
            "progressive": "1", "sample_aspect_num": "1", "sample_aspect_den": "1",
            "display_aspect_num": "9", "display_aspect_den": "16", "colorspace": "709"})

        total = self.total_frames()
        for t in self.video_tracks:           # text tracks span the whole reel
            if t.is_text:
                t.text_total = total

        # black background producer
        blk = ET.SubElement(mlt, "producer", {"id": "producer0", "in": "0", "out": str(total)})
        _prop(blk, "length", "2147483647")
        _prop(blk, "eof", "continue")
        _prop(blk, "resource", "black")
        _prop(blk, "aspect_ratio", "1")
        _prop(blk, "mlt_service", "color")
        _prop(blk, "kdenlive:playlistid", "black_track")
        _prop(blk, "mlt_image_format", "rgba")
        _prop(blk, "set.test_audio", "0")

        # transparent producer for text tracks (subtitle burns onto it; rest stays clear). Registered as
        # a real bin clip (kdenlive:id + a main_bin entry) so Kdenlive doesn't flag it "unreferenced".
        if any(t.is_text for t in self.video_tracks):
            tkid = self._next_kdid; self._next_kdid += 1
            self._transparent = (tkid, total)
            tp = ET.SubElement(mlt, "producer", {"id": "transparent", "in": "0", "out": str(total)})
            _prop(tp, "length", "2147483647")
            _prop(tp, "eof", "continue")
            _prop(tp, "resource", "#00000000")
            _prop(tp, "mlt_service", "color")
            _prop(tp, "mlt_image_format", "rgba")
            _prop(tp, "set.test_audio", "0")
            _prop(tp, "kdenlive:id", str(tkid))
            _prop(tp, "kdenlive:control_uuid", uuid_braced())
            _prop(tp, "kdenlive:clipname", "transparent")
            _prop(tp, "kdenlive:folderid", "-1")

        # bin master chains (one per media)
        for m in self._media.values():
            m.master_chain_id = ids.chain()
            self._emit_chain(mlt, m.master_chain_id, m, test_audio=None, test_image=None)

        # per-track chain copies (audio/video stream-disabled) + the track tractors
        tracks = self._tracks_in_order()
        track_tractor_ids = []
        for t in tracks:
            # one copy per distinct media used on this track
            copy_id = {}
            for m in dict.fromkeys(p.media for p in t.places):
                cid = ids.chain()
                if t.kind == "video":
                    self._emit_chain(mlt, cid, m, test_audio=1, test_image=0)
                else:
                    self._emit_chain(mlt, cid, m, test_audio=0, test_image=1)
                copy_id[m.path] = cid
            track_tractor_ids.append(self._emit_track(mlt, t, copy_id, ids))

        # the sequence tractor
        self._emit_sequence(mlt, tracks, track_tractor_ids, total, ids)
        # the bin
        self._emit_main_bin(mlt, total)
        # project wrapper tractor
        pj = ET.SubElement(mlt, "tractor", {"id": ids.tractor(), "in": "0", "out": str(total)})
        _prop(pj, "kdenlive:projectTractor", "1")
        ET.SubElement(pj, "track", {"producer": self.seq_uuid, "in": "0", "out": str(total)})

        ET.indent(mlt, space=" ")
        return b"<?xml version='1.0' encoding='utf-8'?>\n" + ET.tostring(mlt, encoding="utf-8")

    def _emit_chain(self, mlt, cid, m, test_audio, test_image):
        nf = m.info["nframes"]
        is_img = m.info.get("is_image")
        ch = ET.SubElement(mlt, "chain", {"id": cid, "out": str(nf - 1)})
        _prop(ch, "length", str(nf))
        _prop(ch, "eof", "pause")
        _prop(ch, "resource", m.proxy or m.path)     # edit off the proxy when present
        # stills use the qimage producer (holds the image for ANY position); avformat would decode only
        # frame 0 and return gray for held frames. video/audio use avformat.
        _prop(ch, "mlt_service", "qimage" if is_img else "avformat")
        if m.proxy:
            _prop(ch, "kdenlive:originalurl", m.path)
            _prop(ch, "kdenlive:proxy", m.proxy)
        _prop(ch, "kdenlive:id", str(m.kdid))
        _prop(ch, "kdenlive:control_uuid", m.control_uuid)
        _prop(ch, "kdenlive:clipname", os.path.basename(m.path))
        _prop(ch, "kdenlive:folderid", "-1")
        if test_audio is not None:
            _prop(ch, "set.test_audio", str(test_audio))
        if test_image is not None:
            _prop(ch, "set.test_image", str(test_image))

    def _emit_track(self, mlt, t, copy_id, ids):
        pl_a = ids.playlist()
        pl_b = ids.playlist()
        # playlist A holds the clips; B is the empty "shadow" lane Kdenlive keeps for transitions
        plA = ET.SubElement(mlt, "playlist", {"id": pl_a})
        plB = ET.SubElement(mlt, "playlist", {"id": pl_b})
        if t.kind == "audio":
            _prop(plA, "kdenlive:audio_track", "1")
            _prop(plB, "kdenlive:audio_track", "1")
        if t.is_text:
            # one transparent clip spanning the reel, with the subtitle burned on via avfilter.subtitles
            e = ET.SubElement(plA, "entry", {"producer": "transparent", "in": "0",
                                             "out": str(max(0, t.text_total - 1))})
            if self._transparent:
                _prop(e, "kdenlive:id", str(self._transparent[0]))
            f = ET.SubElement(e, "filter", {"id": ids.filter()})
            _prop(f, "av.alpha", "1")
            _prop(f, "av.filename", t.text_ass)
            _prop(f, "mlt_service", "avfilter.subtitles")
            _prop(f, "kdenlive_id", "avfilter.subtitles")
        # entries + blanks
        cursor = 0
        for p in sorted(t.places, key=lambda x: x.position):
            if p.position > cursor:
                ET.SubElement(plA, "blank", {"length": str(p.position - cursor)})
            elif p.position < cursor:
                continue                      # overlap guard: skip a clip that would collide
            e = ET.SubElement(plA, "entry", {
                "producer": copy_id[p.media.path],
                "in": str(p.src_in), "out": str(p.src_in + p.length - 1)})
            _prop(e, "kdenlive:id", str(p.media.kdid))
            for f in p.filters:
                self._emit_filter(e, f, ids)
            cursor = p.position + p.length

        tr_id = ids.tractor()
        tr = ET.SubElement(mlt, "tractor", {"id": tr_id, "in": "0"})
        if t.kind == "audio":
            _prop(tr, "kdenlive:audio_track", "1")
        _prop(tr, "kdenlive:track_name", t.name)
        _prop(tr, "kdenlive:trackheight", "60")
        _prop(tr, "kdenlive:collapsed", "0")
        # video tracks normally mute their (absent) audio = hide="audio"; a hidden style band
        # disables video output too = hide="both" (Kdenlive shows it as a 1-click "disable track" toggle)
        hide = "video" if t.kind == "audio" else ("both" if t.hidden else "audio")
        ET.SubElement(tr, "track", {"hide": hide, "producer": pl_a})
        ET.SubElement(tr, "track", {"hide": hide, "producer": pl_b})
        if t.kind == "audio":
            for svc, extra in (("volume", [("window", "75"), ("max_gain", "20dB"), ("channel_mask", "-1")]),
                               ("panner", [("channel", "-1"), ("start", "0.5")]),
                               ("audiolevel", [("iec_scale", "0"), ("dbpeak", "1")])):
                f = ET.SubElement(tr, "filter", {"id": ids.filter()})
                for k, v in extra:
                    _prop(f, k, v)
                _prop(f, "mlt_service", svc)
                _prop(f, "internal_added", "237")
                _prop(f, "disable", "1")
        return tr_id

    def _emit_filter(self, parent, f, ids):
        fe = ET.SubElement(parent, "filter", {"id": ids.filter()})
        for k, v in f.props:
            _prop(fe, k, v)
        _prop(fe, "mlt_service", f.service)
        _prop(fe, "kdenlive_id", f.kdenlive_id)

    def _emit_sequence(self, mlt, tracks, track_tractor_ids, total, ids):
        seq = ET.SubElement(mlt, "tractor", {"id": self.seq_uuid, "in": "0", "out": str(total)})
        n = len(tracks)
        first_video_idx = (len(self.audio_tracks) + 1) if self.video_tracks else (n)
        sp = {
            "kdenlive:uuid": self.seq_uuid,
            "kdenlive:clipname": "Sequence 1",
            "kdenlive:sequenceproperties.hasAudio": "1",
            "kdenlive:sequenceproperties.hasVideo": "1",
            "kdenlive:sequenceproperties.activeTrack": str(first_video_idx),
            "kdenlive:sequenceproperties.tracksCount": str(n),
            "kdenlive:sequenceproperties.documentuuid": self.seq_uuid,
            "kdenlive:control_uuid": self.seq_uuid,
            "kdenlive:duration": str(total),
            "kdenlive:maxduration": str(total),
            "kdenlive:producer_type": "17",
            "kdenlive:id": "3",
            "kdenlive:clip_type": "0",
            "kdenlive:folderid": "2",
            "kdenlive:sequenceproperties.audioTarget": str(len(self.audio_tracks)),
            "kdenlive:sequenceproperties.videoTarget": str(first_video_idx),
            "kdenlive:sequenceproperties.tracks": str(n),
        }
        for k, v in sp.items():
            _prop(seq, k, v)
        if self.subtitle:
            _prop(seq, "kdenlive:sequenceproperties.subtitlesList", json.dumps(
                [{"file": self._ass_name(), "id": 0, "name": self.subtitle.name}]))
        # tracks: background first, then each track-tractor
        ET.SubElement(seq, "track", {"producer": "producer0"})
        for tid in track_tractor_ids:
            ET.SubElement(seq, "track", {"producer": tid})
        # per-track compositing transitions (audio=mix, video=qtblend over the accumulated output)
        for i, t in enumerate(tracks, start=1):
            if t.kind == "audio":
                tr = ET.SubElement(seq, "transition", {"id": ids.transition()})
                _prop(tr, "a_track", "0"); _prop(tr, "b_track", str(i))
                _prop(tr, "mlt_service", "mix"); _prop(tr, "kdenlive_id", "mix")
                _prop(tr, "internal_added", "237"); _prop(tr, "always_active", "1")
                _prop(tr, "accepts_blanks", "1"); _prop(tr, "sum", "1")
            else:
                tr = ET.SubElement(seq, "transition", {"id": ids.transition()})
                _prop(tr, "a_track", "0"); _prop(tr, "b_track", str(i))
                _prop(tr, "compositing", "0"); _prop(tr, "distort", "0")
                _prop(tr, "rotate_center", "0")
                _prop(tr, "mlt_service", "qtblend"); _prop(tr, "kdenlive_id", "qtblend")
                _prop(tr, "internal_added", "237"); _prop(tr, "always_active", "1")
        # subtitle filter on the sequence tractor
        if self.subtitle:
            f = ET.SubElement(seq, "filter", {"id": ids.filter()})
            _prop(f, "av.alpha", "1")
            _prop(f, "av.filename", os.path.join(self.root, self._ass_name()))
            _prop(f, "mlt_service", "avfilter.subtitles")
            _prop(f, "internal_added", "237")

    def _emit_main_bin(self, mlt, total):
        mb = ET.SubElement(mlt, "playlist", {"id": "main_bin"})
        _prop(mb, "kdenlive:folder.-1.2", "Sequences")
        _prop(mb, "kdenlive:sequenceFolder", "2")
        dp = {
            "kdenlive:docproperties.audioChannels": "2",
            "kdenlive:docproperties.documentid": self.document_id,
            "kdenlive:docproperties.kdenliveversion": "26.04.2",
            "kdenlive:docproperties.version": "1.1",
            "kdenlive:docproperties.uuid": self.seq_uuid,
            "kdenlive:docproperties.opensequences": self.seq_uuid,
            "kdenlive:docproperties.activetimeline": self.seq_uuid,
            "kdenlive:docproperties.profile": "",
            "kdenlive:docproperties.enableproxy": "1" if self.uses_proxy() else "0",
            "kdenlive:docproperties.proxyextension": "mov",
            "kdenlive:docproperties.proxyresize": "640",
            "kdenlive:docproperties.proxyparams":
                "-vf scale=-2:640 -codec:v libx264 -crf 23 -preset veryfast -codec:a aac",
        }
        for k, v in dp.items():
            _prop(mb, k, v)
        _prop(mb, "xml_retain", "1")
        ET.SubElement(mb, "entry", {"producer": self.seq_uuid, "in": "0", "out": "0"})
        for m in self._media.values():
            ET.SubElement(mb, "entry", {"producer": m.master_chain_id,
                                        "in": "0", "out": str(m.info["nframes"] - 1)})
        if self._transparent:                  # register the text-track transparent clip in the bin
            ET.SubElement(mb, "entry", {"producer": "transparent", "in": "0",
                                        "out": str(max(0, self._transparent[1] - 1))})

    def _ass_name(self):
        return os.path.basename(self.save_path) + ".ass" if getattr(self, "save_path", None) \
            else self.name + ".kdenlive.ass"

    def save(self, path):
        self.save_path = os.path.abspath(path)
        if self.subtitle:
            self._write_ass(os.path.join(os.path.dirname(self.save_path), self._ass_name()))
        data = self.to_xml()
        tmp = self.save_path + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(data)
        os.replace(tmp, self.save_path)
        return self.save_path

    def _write_ass(self, ass_path):
        write_ass(ass_path, self.subtitle.events, self.subtitle.style)


class _IdGen:
    def __init__(self):
        self._c = {"chain": 0, "playlist": 0, "tractor": 0, "filter": 0, "transition": 0}

    def _n(self, k):
        v = self._c[k]; self._c[k] += 1; return "%s%d" % (k, v)

    def chain(self): return self._n("chain")
    def playlist(self): return self._n("playlist")
    def tractor(self): return self._n("tractor")
    def filter(self): return self._n("filter")
    def transition(self): return self._n("transition")


def _prop(parent, name, value):
    p = ET.SubElement(parent, "property", {"name": name})
    p.text = str(value)
    return p


# ---- .ass subtitle styling (shared by the global subtitle + per-style text tracks) ----
# Field order: Name,Fontname,Fontsize,Primary,Secondary,Outline,Back,Bold,Italic,Underline,StrikeOut,
#              ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment(18),MarginL,MarginR,MarginV(21),Encoding
DEFAULT_STYLE_FIELDS = ("Default,Times New Roman,72,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,"
                        "-1,0,0,0,100,100,0,0,1,3,0,2,40,40,120,1")
DEFAULT_STYLE = "Style: " + DEFAULT_STYLE_FIELDS

KEYWORD_FONT = "Helvetica Neue"   # the jakebeau_ "loud voice" (Arial fallback if Neue is absent)
KEYWORD_FONTSIZE = 116            # larger than the base 72 so keywords punch (scale + weight, no color)


def ass_keyword(token):
    r"""Wrap a single caption token in an inline ASS override so it renders in the jakebeau_ loud
    voice — Heavy Helvetica Neue (Arial fallback), larger + bold, then resets to the Default (Times
    New Roman) serif style for the rest of the line. Per the brand, the keyword punches via scale +
    weight only — white, never color (the rationed #0000EE accent is reserved for the design bands).
    \b1 pulls the heavy/bold face; \fs bumps size so the one loud word reads against the serif body."""
    return "{\\fn%s\\fs%d\\b1}%s{\\r}" % (KEYWORD_FONT, KEYWORD_FONTSIZE, token)


def ass_style_line(alignment=2, marginv=120):
    """A .ass Style line with a given numpad Alignment (2=bottom,5=middle,8=top) + MarginV (px)."""
    f = DEFAULT_STYLE_FIELDS.split(",")
    f[18] = str(alignment)
    f[21] = str(marginv)
    return "Style: " + ",".join(f)


def write_ass(path, events, style=None):
    """Write an .ass subtitle file from events [(start_frame, end_frame, text), ...] at project fps."""
    def tc(fr):
        s = fr / FPS
        return "%d:%02d:%05.2f" % (int(s // 3600), int((s % 3600) // 60), s % 60)
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % WIDTH, "PlayResY: %d" % HEIGHT, "",
             "[V4+ Styles]",
             "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
             "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
             "Alignment,MarginL,MarginR,MarginV,Encoding",
             style or DEFAULT_STYLE, "",
             "[Events]",
             "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for a, b, text in events:
        lines.append("Dialogue: 0,%s,%s,Default,,0,0,0,,%s" % (tc(a), tc(b), str(text).replace("\n", "\\N")))
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
