---
name: jianying-draft-creator
description: 从现有视频/音频文件生成剪映草稿，支持自动添加镜头、配音、字幕，生成可直接在剪映中打开的草稿项目
---

# 剪映草稿生成器

从已有的视频镜头和音频文件生成剪映草稿，可在 Linux 服务器上生成草稿，然后复制到 Windows 的剪映中打开编辑和导出。

## 使用场景

- 已有 ComfyUI 或其他方式生成的视频镜头
- 已有 edge-tts 或其他方式生成的配音
- 想在剪映中添加特效、转场、字幕等后期处理

## 前置条件

```bash
# 安装依赖
pip3 install pymediainfo

# 确认 jianying-editor-skill 已安装
ls ~/.hermes/skills/jianying-editor/scripts/jy_wrapper.py
```

## 基本用法

```python
#!/usr/bin/env python3
import os
import sys
import shutil
import json
import subprocess

# 设置 skill 路径
SKILL_ROOT = "/home/USER/.hermes/skills/jianying-editor"
sys.path.insert(0, os.path.join(SKILL_ROOT, "scripts"))
os.environ["JY_SKILL_ROOT"] = SKILL_ROOT

from jy_wrapper import JyProject

# 创建项目
project = JyProject("项目名称", width=480, height=832, overwrite=True)

# 获取草稿路径和 materials 目录
draft_path = os.path.join(project.root, project.name)
materials_dir = os.path.join(draft_path, "materials")
os.makedirs(materials_dir, exist_ok=True)

# 复制素材并添加到时间轴
# ... (见下方完整示例)

# 保存后修改路径为相对路径
# ... (必须步骤)
```

## 完整脚本模板

```python
#!/usr/bin/env python3
"""生成剪映草稿模板"""
import os
import sys
import shutil
import json
import subprocess

SKILL_ROOT = "/home/USER/.hermes/skills/jianying-editor"
sys.path.insert(0, os.path.join(SKILL_ROOT, "scripts"))
os.environ["JY_SKILL_ROOT"] = SKILL_ROOT

from jy_wrapper import JyProject

def get_video_duration(video_path):
    """用 ffprobe 获取视频时长（微秒）"""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", video_path],
            capture_output=True, text=True
        )
        duration_sec = float(result.stdout.strip())
        return int(duration_sec * 1000000)
    except:
        return 6000000  # 默认6秒

def fix_paths_to_relative(draft_content_path):
    """将 JSON 中的绝对路径改为相对路径"""
    with open(draft_content_path, 'r', encoding='utf-8') as f:
        content = json.load(f)

    for video in content.get('materials', {}).get('videos', []):
        if 'path' in video:
            video['path'] = f"materials/{os.path.basename(video['path'])}"

    for audio in content.get('materials', {}).get('audios', []):
        if 'path' in audio:
            audio['path'] = f"materials/{os.path.basename(audio['path'])}"

    with open(draft_content_path, 'w', encoding='utf-8') as f:
        json.dump(content, f, ensure_ascii=False, indent=4)

def main():
    RAW_DIR = "/data/raw"  # 修改为你的素材目录
    PROJECT_NAME = "我的项目"  # 修改为项目名称

    project = JyProject(PROJECT_NAME, width=480, height=832, overwrite=True)
    draft_path = os.path.join(project.root, project.name)
    materials_dir = os.path.join(draft_path, "materials")
    os.makedirs(materials_dir, exist_ok=True)

    # 添加视频镜头
    cursor = 0
    for i in range(1, 51):  # shot1 ~ shot50
        src = os.path.join(RAW_DIR, f"shot{i}.mp4")
        if not os.path.exists(src):
            continue

        dst = os.path.join(materials_dir, f"shot{i}.mp4")
        shutil.copy2(src, dst)

        duration = get_video_duration(src)
        project.add_media_safe(dst, start_time=cursor, duration=duration, track_name="VideoTrack")
        cursor += duration

    # 添加音频
    narration_src = os.path.join(RAW_DIR, "narration_raw.mp3")
    if os.path.exists(narration_src):
        narration_dst = os.path.join(materials_dir, "narration_raw.mp3")
        shutil.copy2(narration_src, narration_dst)
        project.add_media_safe(narration_dst, start_time=0, duration=None, track_name="AudioTrack")

    # 添加字幕
    project.add_text_simple(
        "标题文字",
        start_time="0.5s", duration="3s",
        track_name="TitleTrack",
        anim_in="墨迹展开"
    )

    # 保存
    result = project.save()

    # 必须：修改路径为相对路径
    draft_content_path = os.path.join(result.get('draft_path'), "draft_content.json")
    fix_paths_to_relative(draft_content_path)

    print(f"草稿已生成: {result.get('draft_path')}")

if __name__ == "__main__":
    main()
```

## 关键坑点

1. **JyProject 没有 fps 参数**：使用默认 30fps，不能传 fps 参数
2. **必须先获取视频时长**：用 ffprobe 获取，否则 SegmentOverlap 错误
3. **必须复制素材到草稿目录**：pyJianYingDraft 使用绝对路径，需要手动复制
4. **必须修改 JSON 路径**：保存后要把绝对路径改为 `materials/xxx` 相对路径
5. **转场/特效 API 问题**：`add_transition_simple` 和 `add_effect_simple` 可能需要调整，当前版本有导入问题

## 使用方法

1. 在 Linux 上运行脚本生成草稿
2. 把生成的草稿文件夹打包：`tar -czf draft.tar.gz 项目名/`
3. 传到 Windows，解压到剪映草稿目录：
   ```
   C:\Users\用户名\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft
   ```
4. 打开剪映，即可看到草稿项目

## 已知问题

- 转场和特效添加失败，需要进一步研究正确的 API 调用方式
- 剪映草稿目录路径包含 Windows 风格路径，但实际是在 Linux 生成的

---

## 添加特效和转场（手动 JSON 方式）

pyJianYingDraft 的 `add_transition_simple` 和 `add_effect_simple` 有 bug，推荐直接修改 JSON。

### 搜索特效/转场 ID

```bash
cd ~/.hermes/skills/jianying-editor

# 搜索转场
python3 scripts/asset_search.py "推近" -c transitions

# 搜索特效
python3 scripts/asset_search.py "老电影" -c video_scene_effects
```

### 转场 JSON 格式

```python
import uuid

# 在 materials.transitions 中添加
transition = {
    "id": uuid.uuid4().hex,
    "category_id": "",
    "category_name": "",
    "duration": 1000000,  # 1秒 = 1000000微秒
    "effect_id": "6724226861666144779",  # 从 metadata 获取
    "is_overlap": False,
    "name": "推近",
    "platform": "all",
    "resource_id": "359359",  # 从 metadata 获取
    "type": "transition"
}

# 在 segment 中引用
segment["transition"] = {
    "id": transition["id"],
    "duration": 1000000
}
```

### 特效 JSON 格式

```python
import uuid

# 在 materials.video_effects 中添加
effect = {
    "id": uuid.uuid4().hex,
    "category_id": "",
    "category_name": "",
    "duration": 3000000,  # 3秒
    "effect_id": "6706773498506777095",  # 从 metadata 获取
    "name": "老电影",
    "platform": "all",
    "resource_id": "635095",  # 从 metadata 获取
    "type": "video_effect"
}

# 在 effect track 中添加 segment
effect_segment = {
    "id": uuid.uuid4().hex,
    "material_id": effect["id"],
    "target_timerange": {
        "start": 6000000,  # 开始时间（微秒）
        "duration": 3000000  # 持续时间（微秒）
    },
    "extra_material_refs": []
}
```

### 免费 vs VIP

特效 metadata 第二个参数表示是否 VIP：
- `False` = 免费，可直接使用
- `True` = 需要剪映会员

```bash
# 查找免费特效
grep "False" ~/.hermes/skills/jianying-editor/scripts/vendor/pyJianYingDraft/metadata/video_scene_effect.py | head -20
```

### 完整示例：添加转场和特效

```python
import json
import uuid

draft_path = "/path/to/draft_content.json"

with open(draft_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 添加转场
transition = {
    "id": uuid.uuid4().hex,
    "category_id": "",
    "category_name": "",
    "duration": 1000000,
    "effect_id": "6724226861666144779",
    "is_overlap": False,
    "name": "推近",
    "platform": "all",
    "resource_id": "359359",
    "type": "transition"
}
data['materials']['transitions'].append(transition)

# 在 segment 中引用转场
video_track = [t for t in data['tracks'] if t['type'] == 'video'][0]
video_track['segments'][1]['transition'] = {
    "id": transition['id'],
    "duration": 1000000
}

# 添加特效
effect = {
    "id": uuid.uuid4().hex,
    "category_id": "",
    "category_name": "",
    "duration": 3000000,
    "effect_id": "6706773498506777095",
    "name": "老电影",
    "platform": "all",
    "resource_id": "635095",
    "type": "video_effect"
}
data['materials']['video_effects'].append(effect)

# 在 effect track 添加 segment
effect_track = [t for t in data['tracks'] if t['type'] == 'effect'][0]
effect_track['segments'].append({
    "id": uuid.uuid4().hex,
    "material_id": effect['id'],
    "target_timerange": {"start": 6000000, "duration": 3000000},
    "extra_material_refs": []
})

# 保存
with open(draft_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

### Windows 路径

如果草稿要在 Windows 剪映中打开，视频路径需要 Windows 绝对路径：
```
C:\Users\Administrator\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft\项目名\materials\shot1.mp4
```

### 常用免费特效（历史权谋适用）

| 特效 | effect_id | resource_id |
|------|-----------|-------------|
| 老电影 | 6706773498506777095 | 635095 |
| 老电影 II | 6865921078858879496 | 898674 |
| 胶片 | 6708624565657932292 | 635097 |
| 复古DV | 6865959646092333576 | 898868 |
| 回忆胶片 | 6987725478912070174 | 1196624 |

### 常用免费转场

| 转场 | effect_id | resource_id | 默认时长 |
|------|-----------|-------------|---------|
| 推近 | 6724226861666144779 | 359359 | 1.0s |
| 拉远 | 6724226338418332167 | 359365 | 1.0s |
| 3D空间 | 7049979667406656014 | 1506926 | 1.5s |

---

### 2026-04-17 验证记录

**问题**: `add_transition_simple` 和 `add_effect_simple` 报错：
- `'Transition' object has no attribute 'value'` 
- `module 'pyJianYingDraft' has no attribute 'EffectMaterial'`

**根本原因**: pyJianYingDraft 的 `__init__.py` 没有导出 `Transition` 类，且 `Transition` 构造函数期望的参数类型与 `_resolve_enum` 返回的不匹配。

**解决方案**: 直接修改 `draft_content.json`，手动添加转场和特效数据（上面的 JSON 方式已验证可用）。

**VIP 特效问题**: `震动光束` 是 VIP 特效（metadata 第二个参数为 `True`），会导致"特效下载失败"。需用免费特效如 `老电影`。

**草稿路径问题**: 剪映提示"素材下载失败"通常是因为路径不对。必须：
1. 询问用户的实际草稿目录（如 `E:\剪映\JianyingPro Drafts\`）
2. 在 JSON 中使用该路径（如 `E:\剪映\JianyingPro Drafts\项目名\materials\shot1.mp4`）
3. 用户需把草稿文件夹放到对应位置

---

### 最小化 JSON 方式（不依赖 pyJianYingDraft）

如果 pyJianYingDraft 的 API 有问题，可以直接生成最小化的 JSON 草稿，只包含视频拼接功能。

```python
import json

# 用户实际的 Windows 草稿路径
user_draft_dir = "E:\\剪映\\JianyingPro Drafts\\特效测试"

draft_data = {
    "canvas_config": {"height": 832, "ratio": "9:16", "width": 480},
    "color_space": 0,
    "config": {"adjust_max_index": 1, "combination_max_index": 1, "maintrack_adsorb": True, "video_mute": False},
    "cover": None,
    "create_time": 0,
    "duration": total_duration_us,  # 所有视频总时长（微秒）
    "fps": 30,
    "id": "unique_draft_id",
    "materials": {
        "audios": [],
        "videos": [
            {
                "id": "video_001",
                "path": f"{user_draft_dir}\\materials\\shot1.mp4",
                "duration": duration_us,
                "height": 832,
                "width": 480,
                "type": "video"
            }
            # ... 更多视频
        ],
        "transitions": [],
        "video_effects": []
    },
    "name": "项目名称",
    "tracks": [
        {
            "id": "video_track_001",
            "type": "video",
            "segments": [
                {
                    "id": "segment_001",
                    "material_id": "video_001",
                    "source_timerange": {"start": 0, "duration": duration_us},
                    "target_timerange": {"start": 0, "duration": duration_us}
                }
                # ... 更多片段
            ]
        }
    ],
    "version": "35.0.0"
}
```

**必须的文件结构**:
```
E:\剪映\JianyingPro Drafts\特效测试\
├── draft_content.json
├── draft_meta_info.json  # 必须包含 draft_fold_path
└── materials\
    ├── shot1.mp4
    ├── shot2.mp4
    └── ...
```

**draft_meta_info.json 必须包含**:
```json
{
    "draft_fold_path": "E:\\剪映\\JianyingPro Drafts\\特效测试",
    "draft_id": "unique_draft_id",
    "draft_name": "特效测试"
}
```

### 特效/转场 "下载失败" 问题（未解决）

即使用正确的 effect_id 和 resource_id，特效仍显示"下载失败"。可能原因：
1. JSON 格式不完整，缺少某些必要字段
2. 剪映需要验证某些服务器端资源
3. pyJianYingDraft 的 metadata 已过时

**当前结论**: 
- ✅ 基本视频拼接可用最小化 JSON 方式
- ❌ 特效和转场尚未解决，需要进一步研究正确的 JSON 格式
