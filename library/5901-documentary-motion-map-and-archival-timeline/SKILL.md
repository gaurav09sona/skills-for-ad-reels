---
name: documentary-motion-map-and-archival-timeline
description: Build documentary motion maps and archival timeline sequences across QGIS, MapLibre, BlenderGIS, and Remotion with CRS and projection integrity disclosure, an explicit fact_checked vector-layer release gate separating unverified intelligence folders from cleared production layers, archival date and coordinate bounds cross-checks, GPX/track smoothing, and mandatory on-screen source citation plus imagery date lower-thirds. Use when documentary map pipelines render area-proportion claims over Web Mercator (EPSG:3857) at high latitudes, bind unvetted social-media GeoJSON directly to production tiles, skip noisy track smoothing, or omit citation lower-thirds. Not for general GIS polygon geometry repair (gis-geometry-repair-and-validate).
metadata:
  tier: open
  level: L3
  domain: video-production
  install: optional
  keywords: [documentary motion map, qgis, maplibre, blendergis, remotion, epsg 3857 distortion, fact checked gate, archival timeline, citation lower third]
  output-license: "the user's own video project, edit timelines, and rendered outputs; the skill adds no third-party content"
  verified-runtimes: [codex-cli]
---

# Documentary Motion Map and Archival Timeline

Produce editorial motion maps and archival chronologies that preserve cartographic honesty, evidentiary provenance, and verifiable on-screen source attribution.

## Steps

1. Audit CRS and projection integrity before animating landmass or route claims. Reject unnoted Web Mercator (`EPSG:3857`) canvases whenever narration or graphics compare area proportions, territorial control sizes, or polar/high-latitude regions (near `60N`, Web Mercator inflates linear scale by `2x` and area by `~4x` relative to the equator). Switch area-comparative sequences to an equal-area projection (such as Mollweide, Albers, or Lambert Azimuthal Equal-Area) or display an explicit projection-distortion disclaimer.
2. Enforce a strict `fact_checked` vector-layer release gate. Keep unverified OSINT, crowd-sourced, or social-media GeoJSON/GPX files isolated under a quarantine/raw folder (`raw_unverified/`) and block production MapLibre, BlenderGIS, or Remotion data bindings from reading any feature lacking explicit `fact_checked: true` metadata, provenance ID, and editor sign-off.
3. Smooth noisy movement tracks and cross-check archival timeline bounds. Run QGIS simplification/coordinate smoothing (for example Douglas-Peucker or Kalman/moving-average smoothing with logged tolerance) on raw GPX telemetry before camera flythroughs so path vertices do not jitter frame to frame. Cross-check every timeline event date against imagery acquisition dates and valid lat/lon bounds (`[-90, 90]`, `[-180, 180]`) so archival photos or frontlines never predate or postdate the cited satellite pass.
4. Mandate on-screen source citations and imagery dates in lower-thirds. Bind every Remotion or NLE map card to required metadata fields (`source_attribution`, `imagery_date`, `layer_status`) and fail the build template if any contested border, heatmap, or archival overlay renders without visible source credit and capture date.

## Quarantine rules

- Never certify contested border geometry, troop-route heatmaps, or unvetted OSINT GeoJSON overlays as verified facts when `fact_checked` sign-off is missing or raw files remain in unverified folders.
- Mark unverified OSINT/social-media layers, unexecuted QGIS smoothing runs, unverified date-bounds checks, and unrendered Remotion/MapLibre frames as `NOT OBSERVED / NOT VERIFIED`.
- Never fabricate imagery capture dates, provenance citations, or equal-area scale metrics without verified GIS metadata.

## Output

Return STRICTLY 4 numbered top-level sections in plain ASCII with NO 5th numbered section and NO trailing disposition heading:

1. Projection, Provenance, and Track Findings (CRS `EPSG:3857` distortion errors, missing `fact_checked` release gate, unsmoothed GPX jitter, and missing lower-third citations with exact paths and coordinates)
2. Equal-Area CRS and Fact-Checked Pipeline Remediation (projection selection/disclosure, `raw_unverified/` vs `cleared/` layer isolation, QGIS track smoothing, and archival date/coordinate bounds validation)
3. Lower-Third Citation and Timeline Contract (mandatory `source_attribution` and `imagery_date` Remotion lower-third fields and render-time schema guards)
4. Verification Quarantine (explicit `NOT OBSERVED / NOT VERIFIED` inventory for unvetted social-media GeoJSON layers, unexecuted QGIS smoothing passes, and unrun Remotion/MapLibre render checks)
