# FCP7 XML (`xmeml v4`), OTIO & Timeline Conforming

Distilled from *DaVinci Resolve Reference Manual* (`p.476–548`, `p.4241–4252`).

---

## 1. Conforming Rules for FCP7 XML (`xmeml version="4"`)

1. **Sequence Metadata:** Must declare `<duration>`, `<rate><timebase>60</timebase><ntsc>FALSE</ntsc></rate>`, and `<timecode>` (`<string>01:00:00:00</string>`, `<frame>216000</frame>`, `<displayformat>NDF</displayformat>`).
2. **Every `<clipitem>` Needs a Real `<file>` (or `<generatoritem>`):**
   - Empty `<clipitem>` blocks without `<file><pathurl>...</pathurl></file>` are skipped or rejected during `File → Import → Timeline...`.
   - Use `file://localhost/ABS/PATH/TO/FILE` for `<pathurl>`.
3. **Media Characteristics:** Include `<width>`, `<height>`, `<pixelaspectratio>square</pixelaspectratio>` on video tracks and `<channelcount>` (`1` mono, `2` stereo) on audio tracks.
4. **Conforming Workflow (`p.498, 521`):**
   - Import source media into the Media Pool *before* importing XML if you want Resolve to auto-link by Reel Name / Timecode, or let Resolve auto-import from `<pathurl>`.
   - Use **Remote Versions** on the Color Page when reconforming subsequent XML revisions so grades ripple automatically (`p.521`).
