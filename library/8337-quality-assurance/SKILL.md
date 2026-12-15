---
name: quality-assurance
description: Runs automated FFprobe, FFmpeg volumedetect, black-frame, safe-zone, and deliverable checks via scripts/validate_project.py plus visual contact-sheet inspection.
---

# Quality Assurance Skill

1. Run `scripts/py scripts/validate_project.py <project_dir> --out-dir output/<plan>/<name>`.
2. Inspect `review/all.jpg` via `read_file` before cleanup removes temporary contact sheets.
3. Verify `review/quality-report.json` passes all automated checks and `output/<plan>/<name>/` contains the exact 5 deliverables (`final-video.mp4`, `thumbnail.png`, `voiceover.wav`, `youtube-metadata.txt`, `instagram-metadata.txt`).
4. Never claim artistic quality from automated checks alone; always pair automated validation with visual frame inspection.
