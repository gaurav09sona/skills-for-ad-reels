---
name: ffmpeg-video-automation
description: Tự động hóa dựng phim và xử lý hậu kỳ bằng FFmpeg CLI: ghép ảnh/clip với hiệu ứng Ken Burns, đốt phụ đề động ASS/SRT kiểu CapCut, cắt khoảng lặng tự động, chuyển tỷ lệ 16:9 sang 9:16, tạo sóng âm audiogram và nén chuẩn mạng xã hội.
---

# FFmpeg Video Automation — Tự Động Hóa Dựng Phim & Hậu Kỳ

## Các Lệnh & Pipeline Chuẩn Dùng Ngay
1. **Ghép ảnh tĩnh + hiệu ứng Ken Burns (zoompan) + giọng đọc MP3**:
   ```bash
   ffmpeg -loop 1 -i cover.jpg -i voice.mp3 -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,zoompan=z='min(zoom+0.0005,1.15)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30" -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out.mp4
   ```
2. **Đốt phụ đề (Burn-in SRT/ASS) với kiểu chữ đẹp**:
   ```bash
   ffmpeg -i input.mp4 -vf "subtitles=subs.srt:force_style='FontName=Arial,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=36'" -c:a copy subtitled.mp4
   ```
3. **Chuyển ngang 16:9 sang dọc 9:16 (nền mờ + khung giữa sắc nét)**:
   ```bash
   ffmpeg -i wide.mp4 -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:v libx264 -crf 18 -c:a copy vertical_9x16.mp4
   ```
4. **Trộn nhạc nền tự động nhỏ lại dưới giọng đọc**:
   ```bash
   ffmpeg -i video.mp4 -i voice.mp3 -i bgm.mp3 -filter_complex "[2:a]volume=0.15[bgm];[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]" -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k final.mp4
   ```
