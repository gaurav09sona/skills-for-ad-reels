# Proposals for `vegas-pro-19/scripts/VegasBuild.cs` — IMPLEMENTED in VegasBuild v2 (22-11-2026)

> Status: P1–P11 were implemented in `staging/VegasBuild.cs`, compiled with the C# 5 compiler, tested in VEGAS 19
> build 341 (envelopes, ducking, adjustment track + track FX, blend, keyframed OFX, velocity envelope, anchored
> text, two renders from one start-up, audio templates in inspect), checked for compatibility (legacy jobs render
> pixel-identically) and merged into the `vegas-pro-19` skill (backup `VegasBuild.cs.bak-20261122`).
> Differences from the text below: `IsAdjustmentTrack` is read-only — adjustment tracks are created with
> `Project.AddVideoAdjustmentTrack()`; `.veg` saving needed `Project.SaveProject` (see the vegas-pro-19 SKILL.md).
> The original proposal text is kept for reference.


Written 22-11-2026 while another agent was using/modifying the `vegas-pro-19` skill, so nothing there was touched.
API names below were checked by reflecting `ScriptPortal.Vegas.dll` (build 341) with Windows PowerShell 5.1 —
the member exists with that signature. **None of this code has been compiled or run inside VEGAS.** Apply one at
a time, run `examples/smoke/run-smoke.ps1`, extend `smoke.json`, and mirror the field in `ffbuild.py` +
`references/engines.md` so both engines keep accepting the same job.

All code is C# 5 (no `$""`, no `?.`, no expression-bodied members) and uses VegasBuild's helpers
(`Num`, `Str`, `Arr`, `Obj`, `TC`, `Warn`, `Log`, `FindPlugin`, `Curve`, `SetOfxParams`).

Verified API surface (reflection): `Envelope(EnvelopeType)`, `Envelope.Points/Min/Max/Neutral`,
`EnvelopePoint(Timecode x, double y[, CurveType])`, `Track.Envelopes.Add(Envelope)`, `EnvelopeType.Volume/Pan/
Composite/FadeToColor/Velocity`, `OFXDoubleParameter.SetValueAtTime(Timecode,double)`, `OFXParameter.IsAnimated`
(settable) / `CanAnimate`, `Track.Effects.Add(Effect)`, `Vegas.AudioFX`, `VideoTrack.CompositeMode`
(`Add, Subtract, Multiply, Screen, Overlay, HardLight, Dodge, Burn, Darken, Lighten, Difference, …`),
`VideoTrack.IsAdjustmentTrack`, `VideoTrack.TrackMotion.MotionKeyframes`, `AudioEvent.PitchLock/PitchSemis/Normalize`,
`Renderer.SupportsAudio`.

---

## P1 — Volume envelope on audio tracks (manual ducking / rides)

Job: `{ "type":"audio", "name":"MUSIC", "volumeEnvelope": [ {"t":0,"db":-8}, {"t":4.85,"db":-8}, {"t":5,"db":-22,"curve":"smooth"} ] }`

```csharp
// in Build(), after the audio track's events are added:
if (t.ContainsKey("volumeEnvelope")) AddDbEnvelope(at, EnvelopeType.Volume, Arr(t, "volumeEnvelope"));

void AddDbEnvelope(Track track, EnvelopeType type, ArrayList pts)
{
    Envelope env = track.Envelopes.FindByType(type);
    if (env == null) { env = new Envelope(type); track.Envelopes.Add(env); }
    Log("envelope " + type + " min=" + env.Min + " max=" + env.Max + " neutral=" + env.Neutral); // check once: volume Y is linear gain, neutral 1
    foreach (Hashtable p in pts)
    {
        double y = type == EnvelopeType.Volume ? Math.Pow(10.0, Num(p, "db", 0) / 20.0) : Num(p, "value", 1);
        y = Math.Max(env.Min, Math.Min(env.Max, y));
        Timecode x = TC(p["t"]);
        EnvelopePoint existing = env.Points.GetPointAtX(x);   // the envelope is created with a point at 0
        if (existing != null) { existing.Y = y; existing.Curve = Curve(Str(p, "curve", "linear")); }
        else env.Points.Add(new EnvelopePoint(x, y, Curve(Str(p, "curve", "linear"))));
    }
}
```
ffbuild equivalent: `volume='<piecewise expr in t>':eval=frame` on each event of the track (same `piecewise()` helper).

## P2 — Automatic ducking from a voice track

Job: `{ "type":"audio", "name":"MUSIC", "volumeDb": -6, "duck": { "under":"VOICE", "db":-14, "attack":0.15, "release":0.5, "mergeGap":1.2 } }`
Speech regions = union of the events of track `under` (gaps shorter than `mergeGap` merged). Music goes down `db`
from `attack` s before each region to its start, comes back over `release` s after it ends.

```csharp
void AddDucking(Project p, AudioTrack music, Hashtable d)
{
    string under = Str(d, "under", "VOICE");
    List<double[]> regs = new List<double[]>();
    foreach (Track tr in p.Tracks)
        if (tr.IsAudio() && string.Equals(tr.Name, under, StringComparison.OrdinalIgnoreCase))
            foreach (TrackEvent ev in tr.Events)
                regs.Add(new double[] { ev.Start.ToMilliseconds() / 1000.0, ev.End.ToMilliseconds() / 1000.0 });
    if (regs.Count == 0) { Warn("duck: no events on track " + under); return; }
    regs.Sort(delegate (double[] a, double[] b) { return a[0].CompareTo(b[0]); });
    double gap = Num(d, "mergeGap", 1.2), att = Num(d, "attack", 0.15), rel = Num(d, "release", 0.5);
    List<double[]> m = new List<double[]>();
    foreach (double[] r in regs)
        if (m.Count > 0 && r[0] - m[m.Count - 1][1] < gap) m[m.Count - 1][1] = Math.Max(m[m.Count - 1][1], r[1]);
        else m.Add(new double[] { r[0], r[1] });
    double low = Math.Pow(10.0, Num(d, "db", -14) / 20.0);
    Envelope env = new Envelope(EnvelopeType.Volume);
    music.Envelopes.Add(env);
    foreach (double[] r in m)
    {
        double a0 = Math.Max(0, r[0] - att);
        AddPoint(env, a0, 1.0); AddPoint(env, r[0], low); AddPoint(env, r[1], low); AddPoint(env, r[1] + rel, 1.0);
    }
    Log("duck: " + m.Count + " regions under " + under);
}
static void AddPoint(Envelope env, double t, double y)
{
    Timecode x = Timecode.FromSeconds(t);
    EnvelopePoint e = env.Points.GetPointAtX(x);
    if (e != null) e.Y = y; else env.Points.Add(new EnvelopePoint(x, y, CurveType.Smooth));
}
// call after all tracks exist (second loop over job["tracks"], since VOICE may come after MUSIC)
```
ffbuild equivalent: same regions → `volume` expression, or `sidechaincompress` (`ffmpeg.md`).

## P3 — Explicit crossfade on overlapping events

The builder relies on VEGAS crossfading overlaps by itself. Adding events from a script does not obviously go
through the UI's "automatic crossfades" option, so make it explicit (harmless if VEGAS already does it):

```csharp
// after all events of a track are added
void CrossfadeOverlaps(Track track, Hashtable t)
{
    TrackEvent prev = null;
    foreach (TrackEvent ev in track.Events)        // Events are kept in time order
    {
        if (prev != null && ev.Start < prev.End)
        {
            Timecode ov = prev.End - ev.Start;
            prev.FadeOut.Length = ov; ev.FadeIn.Length = ov;
            prev.FadeOut.Curve = CurveType.Smooth; ev.FadeIn.Curve = CurveType.Smooth; // equal-power-ish for audio
        }
        prev = ev;
    }
}
```

## P4 — Opacity (Composite Level) envelope on video tracks

Job: `{ "type":"video", "name":"LOGO", "opacityEnvelope": [ {"t":0,"value":0}, {"t":0.5,"value":1,"curve":"smooth"} ] }`
```csharp
if (t.ContainsKey("opacityEnvelope")) AddDbEnvelope(vt, EnvelopeType.Composite, Arr(t, "opacityEnvelope")); // value 0..1
```

## P5 — Keyframed FX parameters

Job: `"fx": [ { "plugin":"Gaussian Blur", "params": { "HorizontalRange": [ {"t":0,"v":0}, {"t":0.4,"v":0.02} ] } } ]`
(an array of `{t,v}` instead of a number = keyframes, t relative to the event).
```csharp
// in SetOfxParams, before the scalar branch for OFXDoubleParameter:
if (prm is OFXDoubleParameter && v is ArrayList && ((ArrayList)v).Count > 0 && ((ArrayList)v)[0] is Hashtable)
{
    OFXDoubleParameter dp = (OFXDoubleParameter)prm;
    if (!prm.CanAnimate) { Warn("parameter " + key + " cannot be animated"); continue; }
    prm.IsAnimated = true;
    foreach (Hashtable k in (ArrayList)v) dp.SetValueAtTime(TC(k["t"]), D(k["v"]));
    prm.ParameterChanged();
    continue;
}
```
(Same pattern for `OFXRGBAParameter`/`OFXDouble2DParameter` if their `SetValueAtTime` overloads exist — check by
reflection first.)

## P6 — Track FX and adjustment tracks (grade everything once)

Job: `{ "type":"video", "name":"GRADE", "adjustment": true, "fx": [ {"plugin":"Color Grading"} ], "events": [] }`
```csharp
if (t.ContainsKey("adjustment")) vt.IsAdjustmentTrack = Bool(t["adjustment"]);   // VEGAS 19 adjustment track
foreach (Hashtable fx in Arr(t, "fx"))
{
    Effect e = new Effect(FindPlugin(type == "audio" ? vegas.AudioFX : vegas.VideoFX, Str(fx, "plugin", "")));
    (type == "audio" ? (Track)at : vt).Effects.Add(e);
    if (fx.ContainsKey("preset")) e.Preset = Str(fx, "preset", "");
    if (fx.ContainsKey("params") && e.IsOFX) SetOfxParams(e.OFXEffect, Obj(fx, "params"));
}
```
Audio FX are DirectX/VST, not OFX: only `preset` applies. Inspect should list `vegas.AudioFX` (P8).

## P7 — Compositing mode per video track

Job: `{ "type":"video", "blend":"Screen" }` (light leaks, glows) / `"Multiply"` (shadows, textures).
```csharp
if (t.ContainsKey("blend")) vt.CompositeMode = (CompositeMode)Enum.Parse(typeof(CompositeMode), Str(t, "blend", "SrcAlpha"), true);
```
ffbuild equivalent: `blend=all_mode=screen` between layers (would need a per-track layer; not implemented).

## P8 — Inspect: audio renderers' templates and audio FX

Today `Inspect()` lists templates only `if (r.SupportsVideo)`, so `Wave (Microsoft)`, `MP3 Audio`, `FLAC Audio`
appear with 0 templates and audio-only delivery can't name a template.
```csharp
if (r.SupportsVideo || r.SupportsAudio)
    foreach (RenderTemplate t in r.Templates)
        ts.Add(t.Name + " | " + (r.SupportsVideo ? t.VideoWidth + "x" + t.VideoHeight + " @ " + t.VideoFrameRate.ToString("0.###", CultureInfo.InvariantCulture) + " | video " + (t.VideoBitrate / 1000) + " kbps" : "audio") + " | " + t.TemplateGuid);
// and
h["audioFX"] = Nodes(vegas.AudioFX);
```
Check that `RenderTemplate.VideoWidth` is not read for audio-only templates (may throw) — hence the guard.

## P9 — Several renders per job (one VEGAS start-up, ~45 s saved per extra output)

Job: `"renders": [ { "file":"out/yt.mp4", "template": {...} }, { "file":"out/master.mov", "renderer":"Apple ProRes", "template":"ProRes HQ - 1920x1080-59.94p" } ]`
```csharp
if (job.ContainsKey("renders"))
{
    ArrayList outs = new ArrayList();
    foreach (Hashtable r in Arr(job, "renders")) outs.Add(Render(r, p));
    result["renders"] = outs;
}
```
(ffbuild: loop over `renders` too, each its own ffmpeg run; or one run with several outputs.)

## P10 — Audio rate without pitch change

Event `rate` on audio changes pitch in VEGAS; ffbuild keeps pitch (atempo). To align, either set
`ae.PitchLock = true` when the job says `"keepPitch": true` (semantics of `PitchLock` vs. stretch method **not
verified** — test by ear) or have ffbuild use `asetrate` when `keepPitch` is false.

## P11 — Small robustness items

- `FindPlugin("")` throws on an `fx` item without `plugin` → skip with `Warn` instead, so shared jobs can carry
  `{ "ffmpeg": "<filter>" }` items without breaking VEGAS.
- Log each derived template's final `VideoWidth/Height/FrameRate/VideoBitrate` read back from the new template.
- Honour `"loop": false` on video events too (today only audio reads `loop`).
