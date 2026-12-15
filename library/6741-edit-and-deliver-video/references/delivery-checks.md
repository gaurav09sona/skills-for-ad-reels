# Delivery checks

These commands read local media. Replace the example path with the export and run them with FFmpeg and ffprobe on the path. The first two also work for silent video. Use the third for a file with audio. An editor’s media inspector and loudness meter can answer the same questions.

## Inspect before comparing with the brief

```sh
ffprobe -v error -show_format -show_streams -of json "delivery.mp4"
```

Inspect duration, stream count, codec, displayed orientation (including rotation), dimensions, sample aspect ratio, frame rate, color tags, audio layout, subtitle tracks and language tags. Confirm the actual language or mix by listening. Inspect individual frame timestamps when cadence looks uneven. Nominal and average rates alone cannot establish variable frame timing. Visible text can be burned in even when there is no subtitle stream. [FFprobe options](https://ffmpeg.org/ffprobe.html)

## Decode the complete picture and audio tracks

```sh
ffmpeg -nostdin -v error -xerror -abort_on empty_output -i "delivery.mp4" -map 0:V -map "0:a?" -f null -
```

A zero exit status means the selected picture and audio tracks completed this decoding check. Compare stream count, resolution, duration and channel layout separately with the intended deliverable. Open any supplied subtitle sidecar with the picture in a player. Toggle captions on to catch duplicate burned-in and selectable copies. [FFmpeg stream mapping and error controls](https://ffmpeg.org/ffmpeg.html) · [Null output](https://ffmpeg.org/ffmpeg-formats.html#null)

## Measure the delivered mix

```sh
ffmpeg -nostdin -hide_banner -nostats -i "delivery.mp4" -map 0:a:0 -af "ebur128=peak=true:framelog=verbose" -f null -
```

Read the final summary’s integrated loudness (LUFS) and true peak. Repeat for alternate mixes by changing the audio index. Listen at the quietest exchange and loudest transition. If the receiver specifies a limit, compare it with the finished file after encoding. For mono intended for dual-mono reproduction, confirm the receiver’s measurement convention. [FFmpeg EBU R128 meter](https://ffmpeg.org/ffmpeg-filters.html#ebur128-1)

## Apply sources within their scope

| Source | Apply when | Decision it supports |
| --- | --- | --- |
| [EBU R 128](https://tech.ebu.ch/publications/r128) | The receiver specifies this programme loudness recommendation. | Use its −23 LUFS programme target and applicable peak provisions and tolerances. A web review copy has its own delivery context. |
| [YouTube recommended upload encoding settings](https://support.google.com/youtube/answer/1722171?hl=en) and [HDR upload guidance](https://support.google.com/youtube/answer/7126552?hl=en) | Preparing an upload for the covered YouTube workflow. Recheck its current guidance for the intended delivery. | The encoding guide recommends preserving capture cadence. HDR metadata should describe the actual grade. A broadcast, archive or different service needs its own settings. |

If a check fails, isolate the cause. An unexpected language calls for track selection. A face clipped at the edge calls for a new reframe. A clipped final syllable calls for a new out point. Re-export the affected version, review the corrected passage and verify the resulting file.
