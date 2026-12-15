# Phase gates and resumable state

| Phase | Exit evidence | If not ready |
|---|---|---|
| Reference | subject selected, source roles and rights recorded | inspect or clarify meaningful ambiguity |
| Base prompt | actionable text and attachment list | write prompt; no fake image |
| Base approval | original image inspected, identity choice recorded | await image or selection |
| Animation prompts | per-row prompts grounded in approved base | prepare only relevant rows |
| Row import | originals present, actual pose count and identity inspected | keep missing/failed rows pending |
| Processing | extracted frames and assembled atlas exist | resolve deterministic tool dependency |
| Validation | actual dimensions/occupancy/alpha checked and motion review status recorded | report failures; request specific repairs |
| Preview | supported states playable, transitions checked | repair renderer independently of image generation |
| Export | minimal files audited and candidate limitations attached | do not bundle whole run |

Resume from evidence, not the last conversational promise. A new base invalidates identity approval for downstream rows. A changed row invalidates its extracted frames, assembled atlas, preview and export. A changed timing value invalidates motion review but does not imply image regeneration. Keep previous outputs as history; record which attempt is active.

`prepare_run.py` writes `run.json` with:
- schema version, name, seed and explicit target format;
- base status/path/evidence;
- ordered row, frame count, source path, status and evidence;
- processing, validation, preview and export status;
- rights, decisions and next action.

Statuses are pending, awaiting-image, needs-review, failed, passed. The generator initializes pending work only; it cannot assert approvals. Use relative artifact paths and do not store tokens or personal chat histories in the journal. Save prompts and original PNGs separately from processed results. Package-specific image paths belong in package metadata, not the full run journal.

Legacy nine-row convention: idle=6, running-right=8, running-left=8, waving=4, jumping=5, failed=8, waiting=6, running=6, review=6; 8 columns, 9 rows, 192×208 cells, 1536×1872 atlas. This is the tested historical sample convention, not a promise about every target runtime. `running` is the work/processing state, distinct from directional movement. No 16 gaze directions are present.
