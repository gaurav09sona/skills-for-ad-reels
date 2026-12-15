# Local production

Rendering uses the open-source HyperFrames CLI (npm package `hyperframes`), run through `npx`. Always run the exact version written in the commands below (`hyperframes@0.9.12`), not the newest one: this skill is tested against that version, and a newer HyperFrames can behave differently (on November 25, 2026, version 0.9.96 stalled at the first frame on the test machine while 0.9.12 rendered the same project in 18 seconds). The version only changes when this skill updates. Verified November 4, 2026 with `hyperframes@0.9.12`: the bundled example built, linted with 0 errors, and rendered a 1920x1080, 60-second MP4.

Requirements: Node.js 18+ (`node --version`), FFmpeg and ffprobe on PATH (`ffmpeg -version`). HyperFrames manages its own headless Chrome; run `npx --yes hyperframes@0.9.12 doctor` if a render fails on dependencies. Use `npx --yes hyperframes@0.9.12 <command> --help` to resolve version-specific flags.

Commands, run from inside the generated project folder (`$PROJECT`):

```bash
cd "$PROJECT"
npx --yes hyperframes@0.9.12 lint
npx --yes hyperframes@0.9.12 validate
npx --yes hyperframes@0.9.12 snapshot --at 1,8,17,27,38,48,58
npx --yes hyperframes@0.9.12 render -o renders/video.mp4 --fps 60 --quality high
ffmpeg -v error -i renders/video.mp4 -f null -
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames -of json renders/video.mp4
```

For a quick preview, render with `--fps 30 --quality draft` first (about 20 seconds for 60 seconds of video on a recent Mac).

Choose snapshot times from the actual scene boundaries, not the example times above. Keep stdout/stderr in the job directory and report a meaningful failure. A running process ID is not a completed render. Cancel by signalling only the job's own process. All outputs are in a new project directory; preserve failed work for diagnosis. No account state is modified, so rollback is simply deleting or reverting the generated project.

The bundled generator copies local GSAP and fonts into each job so rendering does not fetch fonts or animation code from CDNs. GSAP is not part of this skill's own files: setup downloads the official file from GSAP's npm package into assets/gsap.min.js (`scripts/ready.py`), and its license notice (https://gsap.com/standard-license) is at the top of that file. Font licensing is in assets/OFL.txt. Do not claim an offline run without testing one.

For a new style reference, use only a video you are allowed to use, inspect its metadata, sample the entire timeline, and inspect dense frame strips around transitions. Do not treat a model summary alone as verification of typography, motion, or audio.
