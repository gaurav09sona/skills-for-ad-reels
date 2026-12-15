# Project schema

`project.json` stores title, duration, frame rate, resolution, aspect ratio, style, budget, provider, approval state, and output paths.

`shots.csv` columns:

`order,shot_id,scene,start,duration,subject,action,composition,camera,lighting,continuity,still_prompt,motion_prompt,negative_prompt,audio_intention,provider,model,cost,status,source_file`

`voice_plan.json` items:

```json
{
  "id": "n01",
  "start": 0.0,
  "end": 4.2,
  "role": "旁白",
  "text": "Line",
  "file": "optional/audio.wav"
}
```

All time values are seconds.
