---
name: edit-video
description: Bộ nhớ kỹ năng edit video bằng code của sếp Đoàn Văn Thịnh. 8 cấp · 40 kỹ năng · 80 flashcard · 80 câu trắc nghiệm. Dùng khi sếp học edit video, hỏi khái niệm codec/FFmpeg/Remotion/MoviePy, muốn ôn tập, ra đề, chấm bài, review code pipeline video, hoặc cần dựng web/app học tập về edit video. Trả lời tiếng Việt, gọi người học là sếp, ngắn gọn, không dùng bảng.
---

# EDIT VIDEO — Skill kỹ năng edit video bằng code

## Tài liệu tham chiếu đi kèm

- `references/flashcards.md`: 80 flashcard (C001–C080) dùng cho ôn tập Leitner 6 hộp.
- `references/quiz.md`: 80 câu trắc nghiệm (Q001–Q080) kèm đáp án và giải thích.

## Quy tắc làm việc

- Trả lời **tiếng Việt**, gọi người học là **sếp**, xưng em/Tom.
- Ngắn gọn, gạch đầu dòng, **không dùng bảng**.
- Công thức Toán–Lý–Hóa viết bằng LaTeX; code để trong khối code.
- Dán nhãn `FACT` / `INFERENCE` / `ASSUMPTION`; chưa kiểm chứng ghi `CHƯA ĐO`, chưa rõ ghi `CHƯA XÁC ĐỊNH`.
- Dữ kiện nhạy thời gian (phiên bản thư viện, API mới): tra cứu trước khi khẳng định.
- Khi sếp hỏi khái niệm: xác định kỹ năng → trả lời theo 4 ý chính + code mẫu (~150 từ) → chốt bằng 1 câu trắc nghiệm để kiểm tra hiểu.
- Khi sếp muốn ôn: dùng flashcard Leitner 6 hộp (0=10phút, 1=1ngày, 2=3ngày, 3=7ngày, 21ngày, 60ngày). Đánh giá 0=Quên, 1=Khó, 2=Được, 3=Dễ.
- Khi sếp muốn thi: trộn ngẫu nhiên từ 80 câu, điểm thang 10, hết giờ tự nộp.
- Khi sếp sai: truy root cause, sửa tối thiểu, chạy lại kiểm tra, giữ vết sửa.

---

## CẤP 1 — NỀN TẢNG VIDEO

### S01 · Codec & container
Codec nén khung hình, container đóng gói video+audio+phụ đề thành một file.
- H.264 phổ biến nhất, H.265/HEVC nén tốt hơn ~50%, AV1 mở nguồn miễn phí
- Container MP4/MOV dùng cho phân phối, MKV cho lưu trữ nhiều track, WebM cho web
- Codec và container độc lập: H.264 có thể nằm trong MP4 hoặc MKV
- Chọn codec theo đích: streaming → H.264/AV1, lưu trữ → H.265, web → VP9/AV1
```bash
ffmpeg -i in.mov -c:v libx264 -c:a aac out.mp4
# đổi container mà không re-encode:
ffmpeg -i in.mkv -c copy out.mp4
```

### S02 · Bitrate & chất lượng
Bitrate quyết định kích thước file và chất lượng — chọn đúng chế độ là chìa khoá.
- CBR: bitrate cố định — tốt cho streaming băng thông ổn định
- VBR: bitrate thay đổi theo cảnh — chất lượng đều hơn, file nhỏ hơn
- CRF (Constant Rate Factor): chế độ chất lượng mục tiêu, 0 mất mát, 18–28 là sweet spot cho H.264
- Bitrate = kích thước file / thời gian; với 1080p30 H.264, 4–8 Mbps là hợp lý
```bash
ffmpeg -i in.mp4 -c:v libx264 -crf 23 -preset medium out.mp4
# VBR với bitrate mục tiêu:
ffmpeg -i in.mp4 -c:v libx264 -b:v 6M -maxrate 8M -bufsize 12M out.mp4
```

### S03 · Framerate & thời gian
Fps quyết định độ mượt, duration và thời gian từng khung hình (PTS/DTS).
- 24 fps điện ảnh, 30 fps truyền hình/web, 60 fps game/smooth, 120+ slow motion
- PTS = Presentation Time Stamp (khi hiển thị), DTS = Decoding Time Stamp (khi giải mã)
- Duration = frame count / fps; sai fps → video chạy nhanh/chậm hoặc lệch tiếng
- Timecode HH:MM:SS:FF hoặc HH:MM:SS.mmm — dùng để cắt chính xác
```bash
ffmpeg -i in.mp4 -r 60 -c:v libx264 out60.mp4
ffmpeg -i in.mp4 -ss 00:01:30.500 -to 00:02:45 -c copy cut.mp4
```

### S04 · Độ phân giải & pixel format
Kích thước khung hình và cách mã hoá màu quyết định chất lượng hình và khả năng tương thích.
- 720p/1080p/1440p/2160p(4K) — số dòng ngang, không phải pixel
- YUV420p: chroma lấy mẫu 2×2, tương thích mọi player; YUV444p giữ nguyên chroma, file to
- RGB cho đồ hoạ máy tính, YUV cho video (tách độ sáng và chroma)
- Pixel format sai → màu lạ, xanh lè, hoặc player từ chối phát
```bash
ffmpeg -i in.mp4 -vf scale=1920:1080 -pix_fmt yuv420p out.mp4
ffmpeg -i in.mp4 -vf scale=3840:2160 -c:v libx265 -crf 20 out4k.mp4
```

### S05 · Audio codec & đồng bộ
Âm thanh nén riêng, đồng bộ với video bằng timestamp, lệch sync là lỗi chết người.
- AAC: chuẩn cho MP4/M4A, tương thích rộng; Opus: mở nguồn, chất lượng cao ở bitrate thấp
- Sample rate 44.1kHz (nhạc), 48kHz (video), 96kHz (audiophile)
- Sync drift: audio chạy nhanh/chậm hơn video do sai sample rate hoặc drop frame
- Kiểm sync bằng clapper, waveform, hoặc so sánh với reference
```bash
ffmpeg -i in.mp4 -c:v copy -c:a aac -b:a 192k out.mp4
ffmpeg -i in.mp4 -ar 48000 -c:a aac out.mp4
```

---

## CẤP 2 — FFMPEG CỐT LÕI

### S06 · Transcode cơ bản
Chuyển đổi codec/container/resolution — lệnh FFmpeg cơ bản nhất.
- Cấu trúc: ffmpeg -i input [options] output
- -c:v codec video, -c:a codec audio, -c copy = không re-encode
- -preset ultrafast→veryslow: tốc độ encode, càng chậm càng nén tốt cùng CRF
- Output extension quyết định container: .mp4, .mkv, .webm, .mov
```bash
ffmpeg -i input.mov -c:v libx264 -preset slow -crf 22 -c:a aac -b:a 192k output.mp4
ffmpeg -i input.mkv -c copy output.mp4
```

### S07 · Cắt & ghép video
Cắt đoạn và nối nhiều file — thao tác edit cơ bản nhất.
- -ss trước -i: cắt nhanh (seek), không chính xác từng frame; -ss sau -i: chính xác nhưng chậm
- -to là thời điểm kết thúc, -t là duration; dùng -to cho chính xác
- concat demuxer: nối file cùng codec, cùng resolution, cùng fps, cùng pixel format
- concat filter: nối file khác thông số, re-encode — linh hoạt nhưng chậm
```bash
ffmpeg -ss 00:01:30 -i in.mp4 -to 00:02:45 -c copy cut.mp4
ffmpeg -i in.mp4 -ss 00:01:30.500 -to 00:02:45.200 -c:v libx264 -crf 22 cut.mp4
ffmpeg -f concat -i list.txt -c copy joined.mp4
```

### S08 · Trích xuất frame & audio
Lấy ảnh từ video hoặc tách audio — dùng cho thumbnail, phân tích, remix.
- -vn: bỏ video stream; -an: bỏ audio stream
- image2 muxer: trích frame thành ảnh (jpg, png, sequence %04d)
- -ss với -frames:v 1: trích 1 frame tại thời điểm, nhanh
- Tách audio: -vn -c:a copy (giữ nguyên) hoặc -c:a libmp3lame (convert)
```bash
ffmpeg -ss 00:01:30 -i in.mp4 -frames:v 1 thumb.jpg
ffmpeg -i in.mp4 -vf fps=1 frame_%04d.png
ffmpeg -i in.mp4 -vn -c:a copy audio.aac
ffmpeg -i in.mp4 -vn -c:a libmp3lame -q:a 2 audio.mp3
```

### S09 · Probe & metadata
Đọc thông tin file: duration, resolution, codec, bitrate — cần trước khi xử lý.
- ffprobe: công cụ đi kèm FFmpeg, đọc metadata stream
- -print_format json: xuất JSON, dễ parse bằng script
- -show_format: thông tin container; -show_streams: thông tin từng stream
- Dùng để validate input, tính duration, chọn codec phù hợp
```bash
ffprobe -v quiet -print_format json -show_format -show_streams in.mp4
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 in.mp4
```

### S10 · Filter đơn giản
Áp dụng hiệu ứng cơ bản: scale, crop, pad, fps, setpts — nền tảng của mọi filter.
- -vf hoặc -filter:v: áp video filter; -af hoặc -filter:a: audio filter
- scale=w:h: đổi kích thước; -1 giữ tỉ lệ; force_original_aspect_ratio giữ tỉ lệ
- crop=w:h:x:y: cắt vùng; x,y là tọa độ góc trái trên
- pad=w:h:x:y: thêm viền; fps=n: đổi framerate; setpts=PTS*n: đổi tốc độ
```bash
ffmpeg -i in.mp4 -vf scale=-2:720 out.mp4
ffmpeg -i in.mp4 -vf crop=1280:720:(iw-1280)/2:(ih-720)/2 out.mp4
ffmpeg -i in.mp4 -vf fps=60 out.mp4
ffmpeg -i in.mp4 -vf setpts=2*PTS out.mp4
```

---

## CẤP 3 — FFMPEG NÂNG CAO

### S11 · Filter graph phức tạp
Kết hợp nhiều filter, xử lý nhiều stream cùng lúc — sức mạnh thực sự của FFmpeg.
- -filter_complex: filter graph với nhiều input/output, dùng cho overlay, split, merge
- [0:v][1:v]overlay: overlay video 1 lên video 0; [0:a][1:a]amix: trộn audio
- [in]split[a][b];[a]scale=720:-1[720p];[b]scale=480:-1[480p];[720p][480p]concat=n=2:v=1:a=0
- stream specifier [0:v] = input 0, video stream; [0:a] = input 0, audio stream
```bash
ffmpeg -i video.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=10:10" out.mp4
ffmpeg -i in.mp4 -filter_complex "[0:v]split[a][b];[b]hue=s=0[gray];[a][gray]hstack" out.mp4
```

### S12 · Overlay & picture-in-picture
Chồng video lên video, tạo hiệu ứng PiP, watermark, intro/outro.
- overlay=x:y: vị trí góc trái trên của video chồng; W,w,H,h là kích thước
- overlay=eof_action=pass: khi video chồng kết thúc, giữ video nền
- overlay=format=yuv420: đảm bảo pixel format tương thích
- shortest=1: kết thúc khi video ngắn hơn hết
```bash
ffmpeg -i main.mp4 -i pip.mp4 -filter_complex "[1:v]scale=320:-1[pip];[0:v][pip]overlay=W-w-10:H-h-10:shortest=1" out.mp4
ffmpeg -i video.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=10:10:format=yuv420" out.mp4
```

### S13 · Drawtext & subtitle
Thêm chữ, watermark text, burn-in subtitle — dùng drawtext filter hoặc subtitle filter.
- drawtext=text='...':x:y:fontsize:fontcolor:fontfile
- %{pts}: hiển thị timecode; %{n}: số frame; %{metadata}: đọc metadata
- subtitles=file.srt: burn-in subtitle từ file SRT/ASS; cần libass
- ass=file.ass: burn-in subtitle ASS với style phức tạp
```bash
ffmpeg -i in.mp4 -vf "drawtext=text='Hello World':x=(w-tw)/2:y=h-th-20:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.5" out.mp4
ffmpeg -i in.mp4 -vf "drawtext=text='%{pts\:hms}':x=10:y=10:fontsize=24:fontcolor=white" out.mp4
ffmpeg -i in.mp4 -vf "subtitles=subs.srt" out.mp4
```

### S14 · Chroma key & mask
Xoá nền xanh/lục, tạo mask, extract alpha — dùng cho VFX, virtual set.
- chromakey=color=green:similarity:blend: xoá màu chỉ định
- colorkey=color: xem chromakey nhưng đơn giản hơn
- alphaextract: tách kênh alpha thành video grayscale; alphamerge: ghép alpha vào video
- lutrgb/lutyuv: tạo mask từ màu sắc, độ sáng
```bash
ffmpeg -i foreground.mp4 -i background.mp4 -filter_complex "[0:v]chromakey=color=green:similarity=0.3:blend=0.1[fg];[1:v][fg]overlay" out.mp4
ffmpeg -i video_with_alpha.mp4 -vf alphaextract alpha.mp4
ffmpeg -i video.mp4 -i alpha.mp4 -filter_complex "[0:v][1:v]alphamerge" out.mp4
```

### S15 · Speed & time manipulation
Slow-mo, fast-mo, reverse, time-lapse — điều khiển thời gian bằng setpts và atempo.
- setpts=PTS*n: slow-mo n lần (video); atempo=n: fast-mo n lần (audio, 0.5–2.0)
- setpts=PTS/n: fast-mo n lần (video); atempo=1/n: slow-mo n lần (audio)
- reverse: đảo ngược video; areverse: đảo ngược audio
- minterpolate: slow-mo mượt bằng nội suy frame (chậm)
```bash
ffmpeg -i in.mp4 -vf setpts=2*PTS -af atempo=0.5 out.mp4
ffmpeg -i in.mp4 -vf setpts=0.25*PTS -af atempo=2.0 out.mp4
ffmpeg -i in.mp4 -vf reverse -af areverse out.mp4
ffmpeg -i in.mp4 -vf minterpolate=fps=120:mi_mode=mci out.mp4
```

---

## CẤP 4 — MOVIEPY & PYTHON

### S16 · MoviePy cơ bản
Thư viện Python cho edit video programmatically — đọc, cắt, ghi video.
- VideoFileClip: load video; write_videofile: ghi video ra file
- subclip(t1, t2): cắt đoạn; resize(newsize): đổi kích thước
- fps, duration, size: thuộc tính đọc được; audio: AudioFileClip hoặc None
- write_videofile(codec='libx264', audio_codec='aac'): chỉ định codec
```python
from moviepy.editor import VideoFileClip
clip = VideoFileClip('input.mp4')
print(f'Duration: {clip.duration}s, Size: {clip.size}, FPS: {clip.fps}')
cut = clip.subclip(10, 30)
cut.write_videofile('output.mp4', codec='libx264', audio_codec='aac')
clip.close()
```

### S17 · Compositing
Ghép nhiều video, tạo PiP, concat, layout — compositing trong MoviePy.
- CompositeVideoClip([clip1, clip2]): chồng video, clip sau lên trên clip trước
- concatenate_videoclips([clip1, clip2]): nối video theo chiều dọc thời gian
- clip1.set_position(('right', 'bottom')): đặt vị trí trong composite
- CompositeVideoClip tự động resize theo clip lớn nhất hoặc size chỉ định
```python
from moviepy.editor import VideoFileClip, CompositeVideoClip, concatenate_videoclips
v1 = VideoFileClip('video1.mp4')
v2 = VideoFileClip('video2.mp4').resize(width=320).set_position(('right', 'bottom'))
pip = CompositeVideoClip([v1, v2])
result = concatenate_videoclips([v1, v2])
result.write_videofile('output.mp4')
```

### S18 · Text & effects
Thêm chữ, màu nền, fade in/out, hiệu ứng đơn giản — TextClip, ColorClip.
- TextClip(text, fontsize, color, font): tạo clip chữ; cần ImageMagick
- ColorClip(size, color, duration): tạo clip màu đơn sắc
- crossfadein(d), crossfadeout(d): fade in/out; fadein(d), fadeout(d): tương tự
- clip.fx(func, *args): áp dụng effect function; có sẵn nhiều effect trong moviepy.video.fx
```python
from moviepy.editor import TextClip, ColorClip, CompositeVideoClip
bg = ColorClip(size=(1920, 1080), color=(0, 0, 0), duration=5)
txt = TextClip('Hello World', fontsize=70, color='white', font='Arial').set_position('center').set_duration(5)
result = CompositeVideoClip([bg, txt])
result.write_videofile('text.mp4')
```

### S19 · Audio handling
Xử lý audio trong MoviePy: load, cắt, fade, ghép, set audio cho video.
- AudioFileClip: load audio; subclip, write_audiofile: tương tự video
- clip.set_audio(audio): gắn audio vào video; clip.audio: đọc audio của video
- audio_fadein(d), audio_fadeout(d): fade audio; vfx.crossfadein cho video
- CompositeAudioClip([audio1, audio2]): trộn nhiều audio; concatenate_audioclips: nối audio
```python
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
video = VideoFileClip('video.mp4')
bgm = AudioFileClip('bgm.mp3').subclip(0, video.duration).audio_fadein(2).audio_fadeout(3)
voice = AudioFileClip('voice.mp3')
mixed = CompositeAudioClip([bgm, voice.set_start(5)])
final = video.set_audio(mixed)
final.write_videofile('output.mp4')
```

### S20 · Custom effects
Tự viết effect bằng numpy — biến đổi từng frame, tạo hiệu ứng độc đáo.
- clip.fl_image(func): áp dụng hàm lên từng frame (numpy array); func nhận RGB array, trả RGB array
- clip.fl(func, apply_to=['mask', 'audio']): áp dụng lên mask, audio
- numpy: thư viện xử lý mảng, nhanh hơn vòng lặp Python gấp 100x
- Ví dụ: đảo ngược màu, grayscale, brightness, contrast, blur
```python
import numpy as np
from moviepy.editor import VideoFileClip
def invert(image): return 255 - image
def grayscale(image):
    gray = np.dot(image[..., :3], [0.299, 0.587, 0.114])
    return np.stack([gray, gray, gray], axis=2).astype(np.uint8)
clip = VideoFileClip('input.mp4')
inverted = clip.fl_image(invert)
inverted.write_videofile('inverted.mp4')
```

---

## CẤP 5 — REMOTION & REACT

### S21 · Remotion setup
Framework React để tạo video declaratively — component-based, data-driven.
- npx create-video@latest: tạo project Remotion
- Composition: định nghĩa video (durationInFrames, fps, width, height)
- useCurrentFrame(): hook lấy frame hiện tại; useVideoConfig(): lấy config video
- render: preview trong browser, render ra file bằng CLI hoặc Lambda
```tsx
import {Composition} from 'remotion';
import {MyVideo} from './MyVideo';
export const RemotionRoot: React.FC = () => (
  <Composition id="MyVideo" component={MyVideo} durationInFrames={150} fps={30} width={1920} height={1080} />
);
```

### S22 · Declarative video
Tạo video bằng React component — interpolate, spring, Sequence.
- interpolate(frame, inputRange, outputRange): nội suy giá trị theo frame
- spring({frame, fps, config}): animation vật lý (bounce, smooth)
- <Sequence from={30} durationInFrames={60}>: hiển thị component từ frame 30 đến 90
- <AbsoluteFill>: container chiếm toàn bộ frame, dùng để chồng layer
```tsx
import {interpolate, spring, useCurrentFrame, useVideoConfig, Sequence, AbsoluteFill} from 'remotion';
export const MyVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const opacity = interpolate(frame, [0, 30], [0, 1], {extrapolateRight: 'clamp'});
  const scale = spring({frame, fps, config: {damping: 10, stiffness: 100}});
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <Sequence from={30} durationInFrames={60}>
        <h1 style={{opacity, transform: `scale(${scale})`, color: 'white'}}>Hello World</h1>
      </Sequence>
    </AbsoluteFill>
  );
};
```

### S23 · Assets & media
Tải ảnh, video, audio, font trong Remotion — staticFile, Img, Video, Audio.
- staticFile('logo.png'): đường dẫn tuyệt đối tới file trong public/
- <Img src={staticFile('logo.png')} />: ảnh, hỗ trợ transparency
- <Video src={staticFile('video.mp4')} />: video, hỗ trợ cắt bằng startFrom, endAt
- <Audio src={staticFile('bgm.mp3')} />: audio, hỗ trợ volume, startFrom
```tsx
import {Img, Video, Audio, staticFile, AbsoluteFill} from 'remotion';
export const MyVideo: React.FC = () => (
  <AbsoluteFill>
    <Video src={staticFile('background.mp4')} startFrom={30} endAt={120} style={{width: '100%', height: '100%'}} />
    <Img src={staticFile('logo.png')} style={{position: 'absolute', top: 20, left: 20, width: 100}} />
    <Audio src={staticFile('bgm.mp3')} volume={0.5} startFrom={60} />
  </AbsoluteFill>
);
```

### S24 · Rendering
Render video ra file — CLI, Lambda, codec selection, parallel rendering.
- npx remotion render MyVideo out/video.mp4: render composition MyVideo ra file
- --codec h264: chỉ định codec; --image-format jpeg: format frame tạm
- --concurrency=4: render 4 frame song song; --enforce-webm-alpha: WebM với alpha
- Lambda: render trên AWS Lambda, nhanh cho video dài hoặc batch
```bash
npx remotion render MyVideo out/video.mp4
npx remotion render MyVideo out/video.mp4 --codec h265
npx remotion render MyVideo out/video.webm --codec vp8 --enforce-webm-alpha
npx remotion lambda render MyVideo out/video.mp4 --region=ap-southeast-1
```

### S25 · Data-driven video
Tạo video từ dữ liệu — inputProps, JSON, batch render nhiều biến thể.
- inputProps: truyền dữ liệu vào composition qua props; dùng để tạo video từ JSON
- renderMedia({inputProps}): render với dữ liệu cụ thể
- renderStill({inputProps}): render 1 frame (thumbnail)
- Batch render: loop qua JSON array, render nhiều video với dữ liệu khác nhau
```tsx
export const MyVideo: React.FC<{name: string; score: number}> = ({name, score}) => (
  <AbsoluteFill style={{backgroundColor: 'black', color: 'white', justifyContent: 'center', alignItems: 'center'}}>
    <h1>{name}</h1><p>Score: {score}</p>
  </AbsoluteFill>
);
```

---

## CẤP 6 — FFMPEG.WASM & WEB

### S26 · FFmpeg.wasm setup
FFmpeg chạy trong trình duyệt — edit video client-side, không cần server.
- @ffmpeg/ffmpeg: package chính; @ffmpeg/util: helper functions
- load(): tải FFmpeg WASM; writeFile(): ghi file vào virtual filesystem; exec(): chạy lệnh
- readFile(): đọc file từ virtual filesystem; toBlobURL(): tải core từ CDN
- Cần SharedArrayBuffer → yêu cầu COOP/COEP headers hoặc origin trial
```ts
import {FFmpeg} from '@ffmpeg/ffmpeg';
import {toBlobURL} from '@ffmpeg/util';
const ffmpeg = new FFmpeg();
async function setup() {
  const baseURL = 'https://unpkg.com/@ffmpeg/core@0.12.6/dist/umd';
  await ffmpeg.load({
    coreURL: await toBlobURL(`${baseURL}/ffmpeg-core.js`, 'text/javascript'),
    wasmURL: await toBlobURL(`${baseURL}/ffmpeg-core.wasm`, 'application/wasm'),
  });
}
```

### S27 · Browser-side transcode
Transcode video trong trình duyệt — cắt, resize, đổi codec, áp filter.
- exec(['-i', 'input.mp4', '-ss', '10', '-to', '30', 'output.mp4']): cắt video
- exec(['-i', 'input.mp4', '-vf', 'scale=1280:720', 'output.mp4']): resize
- exec(['-i', 'input.mp4', '-c:v', 'libx264', '-crf', '23', 'output.mp4']): transcode
- Progress event: ffmpeg.on('progress', ({progress}) => ...) để hiển thị thanh tiến trình
```ts
ffmpeg.on('progress', ({progress, time}) => {
  console.log(`Progress: ${(progress * 100).toFixed(2)}%`);
});
async function cutVideo(file: File, start: number, end: number) {
  await ffmpeg.writeFile('input.mp4', await fetchFile(file));
  await ffmpeg.exec(['-i', 'input.mp4', '-ss', String(start), '-to', String(end), '-c', 'copy', 'output.mp4']);
  const data = await ffmpeg.readFile('output.mp4');
  return new Blob([data.buffer], {type: 'video/mp4'});
}
```

### S28 · WebCodecs API
API trình duyệt cho encode/decode video/audio trực tiếp — nhanh hơn FFmpeg.wasm cho một số tác vụ.
- VideoEncoder: encode VideoFrame thành EncodedVideoChunk (H.264, VP9, AV1)
- VideoDecoder: decode EncodedVideoChunk thành VideoFrame
- VideoFrame: frame video, có thể tạo từ canvas, <video>, hoặc MediaStream
- TransformStream: xử lý frame theo pipeline, dùng với ReadableStream/WritableStream
```js
const encoder = new VideoEncoder({
  output: (chunk, meta) => console.log('Encoded chunk:', chunk.type, chunk.timestamp),
  error: (e) => console.error(e),
});
encoder.configure({codec: 'avc1.42001f', width: 1280, height: 720, bitrate: 2_000_000, framerate: 30});
const canvas = document.createElement('canvas');
canvas.width = 1280; canvas.height = 720;
const frame = new VideoFrame(canvas, {timestamp: performance.now() * 1000});
encoder.encode(frame, {keyFrame: true});
frame.close();
```

### S29 · MediaRecorder & canvas
Ghi video từ canvas hoặc MediaStream — dùng cho screen recording, camera capture.
- MediaRecorder(stream, options): ghi MediaStream thành blob (WebM, MP4)
- canvas.captureStream(fps): tạo MediaStream từ canvas
- MediaRecorder.start(timeslice): ghi theo đoạn; ondataavailable: nhận blob
- MimeType: 'video/webm;codecs=vp9', 'video/mp4' (Safari)
```js
const canvas = document.createElement('canvas');
canvas.width = 1280; canvas.height = 720;
const stream = canvas.captureStream(30);
const recorder = new MediaRecorder(stream, {mimeType: 'video/webm;codecs=vp9', videoBitsPerSecond: 2_500_000});
const chunks = [];
recorder.ondataavailable = (e) => chunks.push(e.data);
recorder.onstop = () => {
  const blob = new Blob(chunks, {type: 'video/webm'});
  document.getElementById('video').src = URL.createObjectURL(blob);
};
recorder.start(1000);
setTimeout(() => recorder.stop(), 5000);
```

### S30 · Streaming & HLS
Phân phối video adaptive — HLS (HTTP Live Streaming), DASH, MSE (Media Source Extensions).
- HLS: chia video thành nhiều file .ts (segments), tạo playlist .m3u8
- DASH: tương tự HLS nhưng chuẩn mở, dùng .mp4 segments
- MSE: API trình duyệt để phát video từ buffer, dùng với HLS.js, dash.js
- hls.js: thư viện phát HLS trên browser không hỗ trợ native (Chrome, Firefox)
```bash
ffmpeg -i input.mp4 -c:v libx264 -c:a aac -hls_time 10 -hls_playlist_type vod output.m3u8
ffmpeg -i input.mp4 -map 0:v -map 0:v -map 0:v -map 0:a \
  -b:v:0 2000k -b:v:1 1000k -b:v:2 500k -c:a aac -b:a 128k \
  -hls_time 10 -master_pl_name master.m3u8 -f hls -hls_playlist_type vod \
  -hls_segment_filename "v%v/segment_%03d.ts" \
  -var_stream_map "v:0,a:0 v:1,a:0 v:2,a:0" output_%v.m3u8
```

---

## CẤP 7 — AUTOMATION & PIPELINE

### S31 · Batch processing
Xử lý hàng loạt video — shell loop, GNU parallel, Python script.
- Shell loop: for f in *.mp4; do ffmpeg -i "$f" ...; done
- GNU parallel: parallel ffmpeg -i {} -c:v libx264 -crf 23 output_{}.mp4 ::: *.mp4
- Python: pathlib.Path.glob('*.mp4'), subprocess.run(['ffmpeg', ...])
- Progress bar: tqdm trong Python, pv trong shell
```bash
for f in *.mp4; do ffmpeg -i "$f" -c:v libx264 -crf 23 "output_${f%.mp4}.mp4"; done
parallel ffmpeg -i {} -c:v libx264 -crf 23 output_{.}.mp4 ::: *.mp4
```
```python
from pathlib import Path
import subprocess
from tqdm import tqdm
for f in tqdm(list(Path('.').glob('*.mp4'))):
    out = f.with_name(f'output_{f.stem}.mp4')
    subprocess.run(['ffmpeg', '-i', str(f), '-c:v', 'libx264', '-crf', '23', str(out)], check=True)
```

### S32 · Python automation
Tự động hoá bằng Python — subprocess, pathlib, error handling, logging.
- subprocess.run(['ffmpeg', ...], capture_output=True, text=True): chạy FFmpeg, bắt output
- pathlib.Path: xử lý đường dẫn, glob, with_suffix, stem, parent
- logging: ghi log thay vì print; log level DEBUG, INFO, WARNING, ERROR
- try/except: bắt lỗi FFmpeg, retry, ghi log
```python
import subprocess, logging
from pathlib import Path
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
def transcode(input_path: Path, output_path: Path) -> bool:
    try:
        subprocess.run(['ffmpeg', '-i', str(input_path), '-c:v', 'libx264', '-crf', '23', str(output_path)], capture_output=True, text=True, check=True)
        logging.info(f'Transcoded {input_path} -> {output_path}')
        return True
    except subprocess.CalledProcessError as e:
        logging.error(f'FFmpeg failed for {input_path}: {e.stderr}')
        return False
```

### S33 · API server
Xây API nhận video, transcode, trả kết quả — FastAPI + FFmpeg, job queue.
- FastAPI: framework Python nhanh, async, tự động docs (Swagger)
- Upload file: UploadFile, lưu vào thư mục tạm
- Job queue: Celery hoặc RQ cho tác vụ dài; trả job_id, client poll kết quả
- Webhook: gọi URL khi job hoàn thành; hoặc SSE/WebSocket cho real-time update
```python
from fastapi import FastAPI, UploadFile, BackgroundTasks
from pathlib import Path
import subprocess, uuid
app = FastAPI()
JOBS = {}
def transcode_job(job_id: str, input_path: Path, output_path: Path):
    try:
        subprocess.run(['ffmpeg', '-i', str(input_path), '-c:v', 'libx264', '-crf', '23', str(output_path)], check=True)
        JOBS[job_id] = {'status': 'completed', 'output': str(output_path)}
    except subprocess.CalledProcessError:
        JOBS[job_id] = {'status': 'failed'}
@app.post('/transcode')
async def transcode(file: UploadFile, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    input_path = Path('temp') / f'{job_id}_{file.filename}'
    output_path = Path('output') / f'{job_id}_{file.filename}'
    input_path.parent.mkdir(exist_ok=True); output_path.parent.mkdir(exist_ok=True)
    with open(input_path, 'wb') as f: f.write(await file.read())
    JOBS[job_id] = {'status': 'processing'}
    background_tasks.add_task(transcode_job, job_id, input_path, output_path)
    return {'job_id': job_id}
```

### S34 · Cloud rendering
Render trên cloud — AWS Lambda, S3, presigned URL, CDN.
- AWS Lambda: chạy code không server, trả tiền theo thời gian chạy; phù hợp render ngắn
- S3: lưu video, tạo presigned URL cho client tải trực tiếp
- CloudFront: CDN, cache video gần người dùng, giảm latency
- Lambda + S3 + CloudFront: kiến trúc chuẩn cho video on-demand
```python
import boto3, subprocess
from pathlib import Path
s3 = boto3.client('s3')
def lambda_handler(event, context):
    bucket, key = event['bucket'], event['key']
    input_path = Path(f'/tmp/{key}')
    output_path = Path(f'/tmp/output_{key}')
    s3.download_file(bucket, key, str(input_path))
    subprocess.run(['ffmpeg', '-i', str(input_path), '-c:v', 'libx264', '-crf', '23', str(output_path)], check=True)
    output_key = f'output/{key}'
    s3.upload_file(str(output_path), bucket, output_key)
    url = s3.generate_presigned_url('get_object', Params={'Bucket': bucket, 'Key': output_key}, ExpiresIn=3600)
    return {'url': url}
```

### S35 · Monitoring & retry
Giám sát job, retry khi lỗi, đảm bảo pipeline ổn định.
- logging: ghi log mọi bước; log level INFO cho thành công, ERROR cho lỗi
- retry: thử lại khi lỗi tạm thời (mạng, timeout); exponential backoff
- idempotent: job chạy lại cho cùng kết quả; tránh duplicate khi retry
- monitoring: Prometheus + Grafana, hoặc CloudWatch; alert khi lỗi rate cao
```python
import logging, time
from pathlib import Path
import subprocess
logging.basicConfig(level=logging.INFO)
def transcode_with_retry(input_path: Path, output_path: Path, max_retries: int = 3) -> bool:
    for attempt in range(max_retries):
        try:
            subprocess.run(['ffmpeg', '-i', str(input_path), '-c:v', 'libx264', '-crf', '23', str(output_path)], check=True)
            logging.info(f'Transcoded {input_path} -> {output_path}')
            return True
        except subprocess.CalledProcessError as e:
            logging.error(f'Attempt {attempt + 1} failed for {input_path}: {e.stderr}')
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    logging.error(f'All {max_retries} attempts failed for {input_path}')
    return False
```

---

## CẤP 8 — PRODUCTION & KINH DOANH

### S36 · Template system
Tạo video từ template — JSON config, parameterized, tái sử dụng.
- Template: video mẫu với placeholders (text, image, color, duration)
- JSON config: truyền dữ liệu vào template, render video cụ thể
- Parameterized: cùng template, nhiều biến thể (khách hàng, sản phẩm, sự kiện)
- Tái sử dụng: tạo 1 template, render hàng nghìn video khác nhau
```json
{"template": "product_intro", "params": {"product_name": "iPhone 15", "price": "$999", "background_image": "iphone15.jpg", "duration": 15}}
```
```ts
import {renderMedia} from '@remotion/lambda';
const config = JSON.parse(fs.readFileSync('config.json', 'utf-8'));
await renderMedia({composition: config.template, inputProps: config.params, outputLocation: `output/${config.params.product_name}.mp4`});
```

### S37 · Thumbnail & A/B testing
Tạo thumbnail, test nhiều biến thể, chọn thumbnail có CTR cao nhất.
- renderStill: render 1 frame làm thumbnail; dùng frame đẹp nhất hoặc thiết kế riêng
- A/B testing: tạo 2–3 thumbnail khác nhau, upload lên platform, so sánh CTR
- CTR (Click-Through Rate): % người click khi thấy thumbnail/link; CTR cao = thumbnail tốt
- Platform: YouTube cho upload 3 thumbnail, tự A/B; Facebook/Instagram chỉ 1
```ts
import {renderStill} from '@remotion/lambda';
await renderStill({composition: 'MyVideo', serveUrl: bundled, imageFormat: 'jpeg', output: 'thumbnail.jpg', inputProps: {name: 'Alice', score: 95}, frame: 75});
```

### S38 · Pricing & packaging
Định giá dịch vụ edit video — per-video, subscription, tier.
- Per-video: tính tiền theo video; phù hợp khách hàng ít, dự án cụ thể
- Subscription: thuê bao tháng; phù hợp khách hàng đều đặn, dự đoán doanh thu
- Tier: nhiều gói (Basic, Pro, Enterprise); mỗi gói có giới hạn (số video, độ dài, tính năng)
- Pricing strategy: giá theo giá trị (value-based), không theo chi phí (cost-based)
```text
Basic: $99/tháng — 10 video/tháng, 60s, 720p, watermark
Pro: $299/tháng — 50 video/tháng, 5 phút, 1080p, không watermark, priority support
Enterprise: Liên hệ — video không giới hạn, 4K, custom template, dedicated support, SLA
```

### S39 · Delivery & CDN
Phân phối video cho khách hàng — S3 + CloudFront, signed URL, expiry.
- S3: lưu trữ video; CloudFront: CDN phân phối; kết hợp tối ưu
- Signed URL: URL có chữ ký, có thời hạn, chỉ người có URL mới tải được
- Expiry: URL hết hạn sau thời gian chỉ định; bảo mật, tránh chia sẻ trái phép
- Cache policy: cache video ở edge, giảm tải S3, tăng tốc phân phối
```python
import boto3
s3 = boto3.client('s3')
s3.upload_file('video.mp4', 'my-bucket', 'videos/video.mp4')
url = s3.generate_presigned_url('get_object', Params={'Bucket': 'my-bucket', 'Key': 'videos/video.mp4'}, ExpiresIn=3600)
```

### S40 · Portfolio & sales
Xây portfolio, bán dịch vụ — showreel, case study, landing page.
- Showreel: video ngắn (1–2 phút) tổng hợp tác phẩm tốt nhất; ấn tượng, chuyên nghiệp
- Case study: mô tả dự án cụ thể — vấn đề, giải pháp, kết quả; chứng minh năng lực
- Landing page: trang giới thiệu dịch vụ, giá, portfolio, contact; tối ưu chuyển đổi
- Sales funnel: thu hút (content) → giáo dục (case study) → chuyển đổi (contact form)
```text
Showreel: 0-5s intro → 5-30s tác phẩm tốt nhất → 30-60s đa dạng thể loại → 60-90s khách hàng lớn → 90-120s outro + CTA
Case study: Vấn đề → Giải pháp → Kết quả (view +300%, CTR 15%) → Testimonial
Landing page: Hero + CTA → Services → Portfolio → Pricing → Testimonials → Contact
```
