# Mode-aware black-border quality gate

Use this reference when changing or debugging library blacklisting.

The indexer runs FFmpeg `cropdetect` over multiple sampled frames. A clip is considered to have persistent large borders only when a majority of usable samples consistently show large borders on both sides of one axis:

- minimum border on each side: 7.5% of that axis;
- minimum combined removed area on that axis: 16%;
- required consistent samples: 60%, with at least 2 samples;
- crop-detect black threshold: 24;
- sampling rate: approximately 5 fps over the interior of the clip.

Top+bottom borders are recorded as `letterbox_top_bottom`; left+right borders as `pillarbox_left_right`.

Detection is followed by presentation classification:

- no persistent large border: `presentation_profile=standard`, eligible for both portrait modes;
- `letterbox_top_bottom` with active aspect ratio at least `1.30`, active height at least `22%` of the frame, and top/bottom imbalance at most `8%` of frame height: `presentation_profile=widescreen_center_only`, eligible only for centered-widescreen portrait output;
- every other persistent large-border layout: `presentation_profile=blacklisted_malformed_frame`, `is_blacklisted=1`, `blacklist_reason=malformed_frame_layout`.

SQLite fields include `border_type`, `presentation_profile`, `fullscreen_vertical_ok`, `widescreen_center_ok`, `is_blacklisted`, `blacklist_reason`, `black_border_score`, `quality_json`, and `quality_scan_version`. The timeline compiler enforces presentation compatibility and hard-excludes every true blacklist row; it never scores or chooses footage.

The scan writes `<library-db>.presentation.txt` for centered-only sources and `<library-db>.blacklisted.txt` for true exclusions. After every index/rescan, report `usable_fullscreen_vertical`, `usable_centered_widescreen_vertical`, `centered_widescreen_only`, and `blacklisted_malformed_frame_layout`.

Only centered-widescreen rendering may reuse the detected `median_crop`, and only for a `widescreen_center_only` source. This removes baked bars before applying the common panel. Never auto-crop a true blacklist row back into the pool.

If the detector changes materially, increment `QUALITY_SCAN_VERSION` so existing unchanged clips are rescanned.
