---
name: threejs-blender-video
description: Tạo video 3D lập trình bằng Three.js/WebGPU (chuyển động camera theo đường cong spline, ánh sáng studio, mô hình GLB/GLTF) và tự động hóa kết xuất Blender Python (bpy) không cần giao diện đồ họa.
---

# Three.js & Blender Code Video — Làm Video 3D Bằng Mã Nguồn

## 1. Video 3D Web (Three.js / React Three Fiber / WebGPU)
- Kết hợp `threejs` + `@remotion/three` (hoặc Playwright capture từng frame theo `window.seekTo(t)`):
  - Dẫn máy quay theo `CatmullRomCurve3` để quỹ đạo bay mượt mà, khóa góc nhìn vào chủ thể bằng `camera.lookAt(target)`.
  - Dùng ánh sáng 3 điểm (Key, Fill, Rim) + Environment HDRI để sản phẩm 3D có độ phản chiếu chân thực.

## 2. Tự Động Hóa Render 3D Bằng Blender Python (`bpy`)
- Chạy render không cần mở cửa sổ GUI:
  ```powershell
  blender -b scene.blend -P render_script.py
  ```
- Trong `render_script.py`: thiết lập `CYCLES` (GPU CUDA/OptiX trên RTX 4060) hoặc `BLENDER_EEVEE_NEXT`, đặt `frame_start`, `frame_end`, độ phân giải `1920x1080`, định dạng `FFMPEG` (`MPEG4` / `H264`) và xuất thẳng ra `.mp4`.
