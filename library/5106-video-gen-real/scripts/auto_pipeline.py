#!/usr/bin/env python3
"""
真正的自动流水线系统
自动检测完成状态，自动执行下一步，全程无需人工干预
"""

import os
import json
import subprocess
import time
import random
import requests
from datetime import datetime
from pathlib import Path

class AutoPipeline:
    def __init__(self, project_dir, total_shots, narration):
        self.project_dir = Path(project_dir)
        self.total_shots = total_shots
        self.narration = narration
        self.comfyui_url = "http://YOUR_COMFYUI_HOST:8188"
        self.status_file = self.project_dir / "pipeline_status.json"
        self.log_file = self.project_dir / "pipeline.log"
        
        # 创建目录
        self.audio_dir = self.project_dir / "audio"
        self.workflow_dir = self.project_dir / "workflow"
        self.raw_dir = self.project_dir / "raw"
        self.final_dir = self.project_dir / "final"
        
        for dir_path in [self.audio_dir, self.workflow_dir, self.raw_dir, self.final_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化状态
        self.init_status()
    
    def init_status(self):
        """初始化状态文件"""
        if not self.status_file.exists():
            status = {
                "current_step": "init",
                "steps": {
                    "script_generated": False,
                    "audio_generated": False,
                    "workflows_generated": False,
                    "comfyui_submitted": False,
                    "videos_rendered": False,
                    "videos_downloaded": False,
                    "audio_video_merged": False,
                    "ai_upscaled": False,
                    "completed": False
                },
                "start_time": datetime.now().isoformat(),
                "last_update": datetime.now().isoformat(),
                "prompt_ids": []
            }
            self.save_status(status)
    
    def load_status(self):
        """加载状态"""
        with open(self.status_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save_status(self, status):
        """保存状态"""
        status["last_update"] = datetime.now().isoformat()
        with open(self.status_file, 'w', encoding='utf-8') as f:
            json.dump(status, f, indent=2, ensure_ascii=False)
    
    def log(self, message):
        """记录日志"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}"
        print(log_message)
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_message + "\n")
    
    def update_step(self, step, value=True):
        """更新步骤状态"""
        status = self.load_status()
        status["steps"][step] = value
        status["current_step"] = step
        self.save_status(status)
        self.log(f"✅ 步骤完成: {step}")
    
    def check_step(self, step):
        """检查步骤是否完成"""
        status = self.load_status()
        return status["steps"].get(step, False)
    
    def generate_script(self):
        """生成文案和script.json"""
        self.log("步骤1: 生成文案和script.json")
        
        # 保存文案
        narration_file = self.project_dir / "narration.txt"
        with open(narration_file, 'w', encoding='utf-8') as f:
            f.write(self.narration)
        
        # 生成script.json
        script_data = {
            "title": self.project_dir.name,
            "total_duration": 0,
            "total_shots": 0,
            "shots": []
        }
        
        # 按句子拆分镜头
        sentences = [s.strip() for s in self.narration.split("\n") if s.strip()]
        total_duration = 0
        
        for i, sentence in enumerate(sentences, 1):
            # 估算时长：每秒4-5个字
            duration = len(sentence) / 4.5
            duration = max(2, min(6, duration))  # 限制在2-6秒
            
            shot = {
                "shot": i,
                "duration": round(duration, 2),
                "words": len(sentence),
                "video_desc": f"场景{i}",
                "video_prompt": f"a Chinese professional in modern office, wearing business attire, {sentence[:20]}..., cinematic lighting, Tang Dynasty style, 8K",
                "audio_text": sentence,
                "start_strength": 0.7,
                "scene_type": "modern",
                "negative_prompt": "nsfw, low quality, blurry, distorted face, extra limbs, bad anatomy, ugly, watermark, text, signature, logo, messy background, duplicate, mutilated, cropped, jpeg artifacts, Indian style, Southeast Asian style"
            }
            script_data["shots"].append(shot)
            total_duration += duration
        
        script_data["total_shots"] = len(script_data["shots"])
        script_data["total_duration"] = round(total_duration, 2)
        
        # 保存script.json
        script_file = self.project_dir / "script.json"
        with open(script_file, 'w', encoding='utf-8') as f:
            json.dump(script_data, f, ensure_ascii=False, indent=2)
        
        self.log(f"✅ 文案生成完成，共 {len(sentences)} 个镜头，预估时长 {total_duration:.1f}秒")
        self.update_step("script_generated")
    
    def generate_audio(self):
        """生成音频"""
        self.log("步骤2: 生成音频")
        
        narration_file = self.project_dir / "narration.txt"
        raw_audio_file = self.audio_dir / "narration_raw.mp3"
        enhanced_audio_file = self.audio_dir / "narration_enhanced.mp3"
        
        # 使用edge-tts生成音频
        edge_tts_path = "/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
        if not os.path.exists(edge_tts_path):
            self.log("❌ edge-tts不存在")
            return False
        
        try:
            # 读取文案内容
            with open(narration_file, 'r', encoding='utf-8') as f:
                narration_text = f.read().strip()
            
            # 生成原始音频
            cmd = [
                edge_tts_path,
                "--voice", "zh-CN-YunxiNeural",
                "--text", narration_text,
                "--rate", "+6%",
                "--volume", "+12%",
                "--pitch", "+12Hz",
                "--write-media", str(raw_audio_file)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                self.log(f"❌ 原始音频生成失败: {result.stderr}")
                return False
            
            # 音频增强
            cmd = [
                "ffmpeg", "-y", "-i", str(raw_audio_file),
                "-af", "highpass=f=80, equalizer=f=3000:t=q:w=2:g=3, equalizer=f=5000:t=q:w=2:g=2, acompressor=threshold=-20dB:ratio=4:attack=5:release=50, volume=14dB",
                str(enhanced_audio_file)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                self.log(f"❌ 音频增强失败: {result.stderr}")
                return False
            
            self.log("✅ 音频生成完成")
            self.update_step("audio_generated")
            return True
            
        except Exception as e:
            self.log(f"❌ 音频生成异常: {e}")
            return False
    
    def generate_workflows(self):
        """生成工作流"""
        self.log("步骤3: 生成工作流")
        
        script_file = self.project_dir / "script.json"
        with open(script_file, 'r', encoding='utf-8') as f:
            script_data = json.load(f)
        
        success_count = 0
        for shot in script_data['shots']:
            workflow_file = self.workflow_dir / f"shot{shot['shot']}.json"
            seed = random.randint(1, 1000000)
            
            try:
                cmd = [
                    "node", 
                    os.path.expanduser("~/.hermes/skills/video-gen-real/scripts/workflow_generator.js"),
                    shot['video_prompt'],
                    str(seed),
                    f"shot{shot['shot']}.mp4",
                    "",  # startFrame (T2V模式)
                    str(shot['duration']),
                    shot['scene_type']
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    with open(workflow_file, 'w', encoding='utf-8') as f:
                        f.write(result.stdout)
                    success_count += 1
                else:
                    self.log(f"❌ 镜头{shot['shot']}工作流生成失败")
                    
            except Exception as e:
                self.log(f"❌ 镜头{shot['shot']}工作流生成异常: {e}")
        
        self.log(f"✅ 工作流生成完成: {success_count}/{len(script_data['shots'])}")
        
        if success_count == len(script_data['shots']):
            self.update_step("workflows_generated")
            return True
        else:
            return False
    
    def submit_to_comfyui(self):
        """提交到ComfyUI"""
        self.log("步骤4: 提交到ComfyUI")
        
        script_file = self.project_dir / "script.json"
        with open(script_file, 'r', encoding='utf-8') as f:
            script_data = json.load(f)
        
        prompt_ids = []
        for shot in script_data['shots']:
            workflow_file = self.workflow_dir / f"shot{shot['shot']}.json"
            
            try:
                with open(workflow_file, 'r', encoding='utf-8') as f:
                    workflow_data = json.load(f)
                
                submit_data = {
                    "prompt": workflow_data.get("prompt", {}),
                    "client_id": "hermes-auto-pipeline"
                }
                
                response = requests.post(f"{self.comfyui_url}/prompt", json=submit_data, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    if 'prompt_id' in result:
                        prompt_ids.append({
                            'shot': shot['shot'],
                            'prompt_id': result['prompt_id'],
                            'duration': shot['duration']
                        })
                else:
                    self.log(f"❌ 镜头{shot['shot']}提交失败")
                    
            except Exception as e:
                self.log(f"❌ 镜头{shot['shot']}提交异常: {e}")
            
            time.sleep(0.5)
        
        # 保存prompt_id映射
        mapping_file = self.project_dir / "prompt_mapping.json"
        with open(mapping_file, 'w', encoding='utf-8') as f:
            json.dump(prompt_ids, f, ensure_ascii=False, indent=2)
        
        # 更新状态
        status = self.load_status()
        status["prompt_ids"] = prompt_ids
        self.save_status(status)
        
        self.log(f"✅ 提交完成: {len(prompt_ids)}/{len(script_data['shots'])}")
        
        if len(prompt_ids) == len(script_data['shots']):
            self.update_step("comfyui_submitted")
            return True
        else:
            return False
    
    def check_videos_rendered(self):
        """检查视频是否渲染完成"""
        raw_files = list(self.raw_dir.glob("*.mp4"))
        return len(raw_files) >= self.total_shots
    
    def download_videos(self):
        """下载视频"""
        self.log("步骤5: 下载视频")
        
        mapping_file = self.project_dir / "prompt_mapping.json"
        with open(mapping_file, 'r', encoding='utf-8') as f:
            prompt_ids = json.load(f)
        
        success_count = 0
        for item in prompt_ids:
            shot_num = item['shot']
            prompt_id = item['prompt_id']
            output_file = self.raw_dir / f"shot{shot_num}.mp4"
            
            # 如果文件已存在，跳过
            if output_file.exists():
                success_count += 1
                continue
            
            try:
                # 获取历史记录
                history_url = f"{self.comfyui_url}/history/{prompt_id}"
                response = requests.get(history_url, timeout=10)
                
                if response.status_code == 200:
                    history = response.json()
                    
                    if prompt_id in history:
                        task_info = history[prompt_id]
                        outputs = task_info.get('outputs', {})
                        
                        # 查找输出文件
                        video_file = None
                        for node_id, node_output in outputs.items():
                            if 'gifs' in node_output:
                                for gif in node_output['gifs']:
                                    if 'filename' in gif:
                                        video_file = gif['filename']
                                        break
                        
                        if video_file:
                            # 下载视频文件
                            download_url = f"{self.comfyui_url}/view?filename={video_file}&type=output"
                            video_response = requests.get(download_url, timeout=30)
                            
                            if video_response.status_code == 200:
                                with open(output_file, 'wb') as f:
                                    f.write(video_response.content)
                                success_count += 1
                            else:
                                self.log(f"❌ 镜头{shot_num}下载失败")
                        else:
                            self.log(f"❌ 镜头{shot_num}未找到输出文件")
                    else:
                        self.log(f"❌ 镜头{shot_num}不在历史记录中")
                else:
                    self.log(f"❌ 镜头{shot_num}获取历史记录失败")
                    
            except Exception as e:
                self.log(f"❌ 镜头{shot_num}下载异常: {e}")
            
            time.sleep(0.2)
        
        self.log(f"✅ 下载完成: {success_count}/{len(prompt_ids)}")
        
        if success_count == len(prompt_ids):
            self.update_step("videos_downloaded")
            return True
        else:
            return False
    
    def merge_audio_video(self):
        """音视频对齐合并"""
        self.log("步骤6: 音视频对齐合并")
        
        # 1. 创建视频concat列表
        concat_list = self.project_dir / "concat_video.txt"
        with open(concat_list, 'w', encoding='utf-8') as f:
            for i in range(1, self.total_shots + 1):
                shot_file = self.raw_dir / f"shot{i}.mp4"
                if shot_file.exists():
                    f.write(f"file '{shot_file}'\n")
        
        # 2. 拼接视频（无音频）
        video_only = self.final_dir / "video_only.mp4"
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(video_only)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                self.log(f"❌ 视频拼接失败: {result.stderr}")
                return False
        except Exception as e:
            self.log(f"❌ 视频拼接异常: {e}")
            return False
        
        # 3. 合并音视频
        final_with_audio = self.final_dir / "final_with_audio.mp4"
        audio_file = self.audio_dir / "narration_enhanced.mp3"
        
        # 获取音频时长
        try:
            cmd = [
                "ffprobe", "-v", "quiet",
                "-show_entries", "format=duration",
                "-of", "csv=p=0",
                str(audio_file)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            audio_duration = float(result.stdout.strip()) if result.returncode == 0 else 10.0
        except:
            audio_duration = 10.0
        
        # 合并音视频
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_only),
            "-i", str(audio_file),
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-map", "0:v", "-map", "1:a",
            "-t", str(audio_duration),
            str(final_with_audio)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                self.log(f"❌ 音视频合并失败: {result.stderr}")
                return False
        except Exception as e:
            self.log(f"❌ 音视频合并异常: {e}")
            return False
        
        self.log("✅ 音视频对齐合并完成")
        self.update_step("audio_video_merged")
        return True
    
    def ai_upscale(self):
        """AI超分"""
        self.log("步骤7: AI超分")
        
        final_with_audio = self.final_dir / "final_with_audio.mp4"
        final_1080p = self.final_dir / "final_1080p.mp4"
        remote_input = "/tmp/input_video.mp4"
        remote_output = "/tmp/output_upscaled.mp4"
        
        # 1. 上传视频到远程服务器
        try:
            cmd = [
                "sshpass", "-p", "YOUR_PASSWORD",
                "scp", "-o", "StrictHostKeyChecking=no",
                str(final_with_audio),
                f"YOUR_SSH_USER@YOUR_COMFYUI_HOST:{remote_input}"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                self.log(f"❌ 上传失败: {result.stderr}")
                return False
        except Exception as e:
            self.log(f"❌ 上传异常: {e}")
            return False
        
        # 2. 执行AI超分
        try:
            cmd = [
                "sshpass", "-p", "YOUR_PASSWORD",
                "ssh", "-o", "StrictHostKeyChecking=no",
                "YOUR_SSH_USER@YOUR_COMFYUI_HOST",
                f"nohup bash -c \"echo 'YOUR_PASSWORD' | sudo -S python3 /home/YOUR_USER/upscale_video.py {remote_input} {remote_output}\" > /tmp/upscale.log 2>&1 &"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                self.log(f"❌ 启动超分任务失败: {result.stderr}")
                return False
        except Exception as e:
            self.log(f"❌ 启动超分任务异常: {e}")
            return False
        
        # 3. 等待超分完成
        max_wait = 300  # 最多等待5分钟
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                cmd = [
                    "sshpass", "-p", "YOUR_PASSWORD",
                    "ssh", "-o", "StrictHostKeyChecking=no",
                    "YOUR_SSH_USER@YOUR_COMFYUI_HOST",
                    "ps aux | grep upscale_video | grep -v grep | wc -l"
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    process_count = int(result.stdout.strip())
                    if process_count == 0:
                        break
                    else:
                        elapsed = int(time.time() - start_time)
                        self.log(f"⏳ 超分进行中... ({elapsed}秒)")
                else:
                    self.log("❌ 检查超分进程失败")
                    
            except Exception as e:
                self.log(f"❌ 检查超分进程异常: {e}")
            
            time.sleep(10)
        
        # 4. 下载超分后的视频
        try:
            cmd = [
                "sshpass", "-p", "YOUR_PASSWORD",
                "scp", "-o", "StrictHostKeyChecking=no",
                f"YOUR_SSH_USER@YOUR_COMFYUI_HOST:{remote_output}",
                str(final_1080p)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                self.log(f"❌ 下载失败: {result.stderr}")
                return False
        except Exception as e:
            self.log(f"❌ 下载异常: {e}")
            return False
        
        # 5. 清理远程临时文件
        try:
            cmd = [
                "sshpass", "-p", "YOUR_PASSWORD",
                "ssh", "-o", "StrictHostKeyChecking=no",
                "YOUR_SSH_USER@YOUR_COMFYUI_HOST",
                f"echo 'YOUR_PASSWORD' | sudo -S rm -f {remote_input} {remote_output}"
            ]
            
            subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except:
            pass
        
        self.log("✅ AI超分完成")
        self.update_step("ai_upscaled")
        return True
    
    def run(self):
        """运行自动流水线"""
        self.log("=== 自动流水线启动 ===")
        self.log(f"项目目录: {self.project_dir}")
        self.log(f"总镜头数: {self.total_shots}")
        self.log(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log("全程自动执行，无需人工干预")
        
        # 主循环
        while True:
            status = self.load_status()
            current_step = status["current_step"]
            
            self.log(f"当前步骤: {current_step}")
            
            # 根据当前步骤执行下一步
            if current_step == "init":
                self.generate_script()
                
            elif current_step == "script_generated":
                self.generate_audio()
                
            elif current_step == "audio_generated":
                self.generate_workflows()
                
            elif current_step == "workflows_generated":
                self.submit_to_comfyui()
                
            elif current_step == "comfyui_submitted":
                if self.check_videos_rendered():
                    self.log("✅ 视频渲染完成")
                    self.update_step("videos_rendered")
                else:
                    raw_count = len(list(self.raw_dir.glob("*.mp4")))
                    self.log(f"⏳ 视频渲染中... ({raw_count}/{self.total_shots})")
                    time.sleep(30)  # 等待30秒后再次检查
                    continue
                    
            elif current_step == "videos_rendered":
                self.download_videos()
                
            elif current_step == "videos_downloaded":
                self.merge_audio_video()
                
            elif current_step == "audio_video_merged":
                self.ai_upscale()
                
            elif current_step == "ai_upscaled":
                self.update_step("completed")
                self.log("🎉 自动流水线完成！")
                self.log(f"最终视频: {self.final_dir / 'final_1080p.mp4'}")
                self.log(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                break
                
            elif current_step == "completed":
                self.log("✅ 任务已完成，退出流水线")
                break
                
            else:
                self.log(f"❌ 未知步骤: {current_step}，重置为init")
                self.init_status()
            
            # 短暂延迟，避免过快循环
            time.sleep(1)

def main():
    """主函数"""
    # 测试用例
    project_dir = "/data/20260414_自动流水线测试_十几秒"
    total_shots = 4
    narration = """职场小技巧分享。
今天教你一招，沟通要简洁。
说话要清晰，表达要准确。
学会这一招，工作更顺利。"""
    
    # 创建自动流水线
    pipeline = AutoPipeline(project_dir, total_shots, narration)
    
    # 运行流水线
    pipeline.run()

if __name__ == "__main__":
    main()