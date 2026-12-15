#!/usr/bin/env python3
"""
从ComfyUI下载视频文件
用法: python3 download_videos.py <项目目录>
"""

import json
import requests
import os
import time
import sys

def download_videos(project_dir):
    """从ComfyUI下载视频文件"""
    raw_dir = f"{project_dir}/raw"
    comfyui_url = "http://YOUR_COMFYUI_HOST:8188"
    
    # 读取prompt_mapping.json
    mapping_file = f"{project_dir}/prompt_mapping.json"
    if not os.path.exists(mapping_file):
        print(f"❌ prompt_mapping.json不存在")
        return False
    
    with open(mapping_file, 'r') as f:
        prompt_ids = json.load(f)
    
    success_count = 0
    # 兼容两种格式：字典格式和列表格式
    if isinstance(prompt_ids, dict):
        # 字典格式: {"shot1": "prompt_id_1", "shot2": "prompt_id_2", ...}
        items = [{"shot": int(k.replace("shot", "")), "prompt_id": v} for k, v in prompt_ids.items()]
    else:
        # 列表格式: [{"shot": 1, "prompt_id": "prompt_id_1"}, ...]
        items = prompt_ids
    
    for item in items:
        shot_num = item['shot']
        prompt_id = item['prompt_id']
        output_file = f"{raw_dir}/shot{shot_num}.mp4"
        
        # 如果文件已存在，跳过
        if os.path.exists(output_file):
            success_count += 1
            continue
        
        try:
            # 获取历史记录
            history_url = f"{comfyui_url}/history/{prompt_id}"
            response = requests.get(history_url, timeout=5)
            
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
                        download_url = f"{comfyui_url}/view?filename={video_file}&type=output"
                        video_response = requests.get(download_url, timeout=10)
                        
                        if video_response.status_code == 200:
                            with open(output_file, 'wb') as f:
                                f.write(video_response.content)
                            
                            file_size = os.path.getsize(output_file)
                            print(f"  ✅ 下载成功: shot{shot_num}.mp4 ({file_size} 字节)")
                            success_count += 1
                        else:
                            print(f"  ❌ 下载失败: HTTP {video_response.status_code}")
                    else:
                        print(f"  ❌ 未找到输出文件")
                else:
                    print(f"  ❌ 任务不在历史记录中")
            else:
                print(f"  ❌ 获取历史记录失败: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ 下载异常: {e}")
        
        time.sleep(0.1)
    
    # 输出结果
    if success_count == len(prompt_ids):
        print(f"✅ 所有视频下载成功")
        return True
    else:
        print(f"⏳ 部分视频下载成功: {success_count}/{len(prompt_ids)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python3 download_videos.py <项目目录>")
        sys.exit(1)
    
    project_dir = sys.argv[1]
    success = download_videos(project_dir)
    sys.exit(0 if success else 1)