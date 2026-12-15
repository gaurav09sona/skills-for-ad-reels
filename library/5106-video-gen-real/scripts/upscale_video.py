#!/usr/bin/env python3
"""
视频 AI 超分脚本 (Real-ESRGAN) - 支持断点续传
用法: python3 upscale_video.py <input.mp4> <output.mp4>
"""
import sys, os, cv2, subprocess, tempfile, shutil, glob

def upscale_video(input_path, output_path):
    import importlib
    rrdbnet_module = importlib.import_module('basicsr.archs.rrdbnet_arch')
    RRDBNet = rrdbnet_module.RRDBNet
    from realesrgan import RealESRGANer

    model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=2)
    model_path = '/path/to/ComfyUI/models/upscale_models/RealESRGAN_x2plus.pth'
    upsampler = RealESRGANer(scale=2, model_path=model_path, model=model, tile=256, tile_pad=10, pre_pad=0, half=True, gpu_id=0)

    cap = cv2.VideoCapture(input_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # 检查是否有之前未完成的进度
    existing_dirs = sorted(glob.glob('/tmp/upscale_*'))
    tmp_dir = None
    done = 0

    if existing_dirs:
        for d in existing_dirs:
            frames = sorted(glob.glob(os.path.join(d, 'frame_*.png')))
            if len(frames) > 0:
                tmp_dir = d
                done = len(frames)
                print(f'发现已有进度: {done}帧，断点续传')
                break

    if tmp_dir is None:
        tmp_dir = tempfile.mkdtemp(prefix='upscale_')
        done = 0

    # 提取音频
    audio_tmp = os.path.join(tmp_dir, 'audio.aac')
    if not os.path.exists(audio_tmp):
        subprocess.run(['ffmpeg', '-y', '-i', input_path, '-vn', '-acodec', 'copy', audio_tmp], capture_output=True)
    has_audio = os.path.exists(audio_tmp)

    # 逐帧超分，跳过已完成的
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1
        if frame_idx <= done:
            continue

        output, _ = upsampler.enhance(frame, outscale=2)
        cv2.imwrite(os.path.join(tmp_dir, f'frame_{frame_idx:06d}.png'), output)

        if frame_idx % 50 == 0:
            print(f'  进度: {frame_idx}/{total_frames} ({frame_idx*100//total_frames}%)')

    cap.release()
    print(f'超分完成: {frame_idx}帧')

    # 合成视频 - 修复：所有 -i 参数必须在编码参数之前
    cmd = ['ffmpeg', '-y', '-framerate', str(fps),
           '-i', os.path.join(tmp_dir, 'frame_%06d.png')]
    if has_audio:
        cmd.extend(['-i', audio_tmp])
    cmd.extend(['-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p'])
    if has_audio:
        cmd.extend(['-c:a', 'copy', '-map', '0:v', '-map', '1:a'])
    cmd.append(output_path)

    print('合成视频...')
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f'ffmpeg 失败:\n{result.stderr}')
        print(f'临时文件保留在: {tmp_dir}')
        sys.exit(1)

    if not os.path.exists(output_path):
        print(f'输出文件未生成: {output_path}')
        print(f'临时文件保留在: {tmp_dir}')
        sys.exit(1)

    # 确认输出后再清理
    shutil.rmtree(tmp_dir)

    size_mb = os.path.getsize(output_path) / (1024*1024)
    print(f'完成: {output_path} ({size_mb:.1f}MB)')

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('用法: python3 upscale_video.py <input.mp4> <output.mp4>')
        sys.exit(1)
    upscale_video(sys.argv[1], sys.argv[2])
