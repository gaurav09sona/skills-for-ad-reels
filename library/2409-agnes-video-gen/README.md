# Agnes Video Gen

> 通用 Agnes AI Video V2.0 API 参考 — 文生视频 · 图生视频 · 关键帧动画，完全免费。

[![Agnes AI](https://img.shields.io/badge/Agnes_AI-Video_V2.0-8b5cf6)](https://agnes-ai.com)
[![Free](https://img.shields.io/badge/Price-Free-success)](https://platform.agnes-ai.com)
[![License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)
[![Languages](https://img.shields.io/badge/SDK-curl_|_Python_|_Node.js-blue)](https://github.com/ChenOneTo/agnes-video-gen)

## 为什么用 Agnes Video

- 🆓 **完全免费**，无需信用卡
- 🎬 电影级质量，支持 4 种工作流
- 🔁 异步生成，API 简洁
- 🎯 关键帧动画 + 多图合成
- 🌍 全球 Top 10 AI Lab（新加坡）

## 快速开始

```bash
# 1. 注册获取 Key → https://platform.agnes-ai.com
export AGNES_API_KEY="sk-your-api-key"

# 2. 提交生成任务
curl -X POST https://apihub.agnes-ai.com/v1/videos \
  -H "Authorization: Bearer $AGNES_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-video-v2.0",
    "prompt": "A cat walking on the beach at sunset, gentle waves, golden light",
    "height": 768, "width": 1152,
    "num_frames": 121, "frame_rate": 24
  }'

# 3. 轮询获取结果
curl https://apihub.agnes-ai.com/v1/videos/{task_id} \
  -H "Authorization: Bearer $AGNES_API_KEY"
# → { "status": "completed", "remixed_from_video_id": "https://..." }
```

## 工作流模式

| 模式 | 说明 | 关键参数 |
|------|------|----------|
| 文生视频 | 文本直接生成 | `prompt` |
| 图生视频 | 图片生成动态 | `image` 单 URL |
| 多图视频 | 多图合成 | `image` 数组 |
| 关键帧动画 | 帧间过渡 | `extra_body.mode: "keyframes"` |

## API 端点

```
Submit:  POST https://apihub.agnes-ai.com/v1/videos
Poll:    GET  https://apihub.agnes-ai.com/v1/videos/{task_id}
Auth:    Bearer <API_KEY>
```

## num_frames 约束（重要）

必须满足 `8n+1` 且 ≤ 441：

| 81 | 121 | 161 | 201 | 241 | 281 | 321 | 361 | 401 | 441 |
|----|-----|-----|-----|-----|-----|-----|-----|-----|-----|

## 时长对照表（frame_rate=24）

| num_frames | 时长 |
|------------|------|
| 81 | ~3.4s |
| 121 | ~5.0s |
| 161 | ~6.7s |
| 241 | ~10.0s |
| 441 | ~18.4s |

## 代码示例

### Python

```python
import httpx, os, time

API_KEY = os.environ["AGNES_API_KEY"]
HEADERS = {"Authorization": f"Bearer {API_KEY}"}

# 提交任务
resp = httpx.post("https://apihub.agnes-ai.com/v1/videos", headers=HEADERS, json={
    "model": "agnes-video-v2.0",
    "prompt": "Waves crashing against rocks at sunset, slow motion, golden light",
    "height": 768, "width": 1152, "num_frames": 121, "frame_rate": 24
})
task_id = resp.json()["task_id"]

# 轮询
while True:
    data = httpx.get(f"https://apihub.agnes-ai.com/v1/videos/{task_id}", headers=HEADERS).json()
    if data["status"] == "completed":
        print(data["remixed_from_video_id"])  # 视频 URL
        break
    elif data["status"] == "failed":
        print("Failed:", data.get("error"))
        break
    time.sleep(10)
```

### Node.js

```js
const API_KEY = process.env.AGNES_API_KEY;

async function generate(prompt) {
  const headers = { "Authorization": `Bearer ${API_KEY}`, "Content-Type": "application/json" };
  const { task_id } = await fetch("https://apihub.agnes-ai.com/v1/videos", {
    method: "POST", headers,
    body: JSON.stringify({ model: "agnes-video-v2.0", prompt, height: 768, width: 1152, num_frames: 121, frame_rate: 24 })
  }).then(r => r.json());

  while (true) {
    await new Promise(r => setTimeout(r, 10000));
    const data = await fetch(`https://apihub.agnes-ai.com/v1/videos/${task_id}`, { headers }).then(r => r.json());
    if (data.status === "completed") return data.remixed_from_video_id;
    if (data.status === "failed") throw new Error(data.error);
  }
}
```

### 图生视频

```python
resp = httpx.post(
    "https://apihub.agnes-ai.com/v1/videos",
    headers={"Authorization": f"Bearer {os.environ['AGNES_API_KEY']}"},
    json={
        "model": "agnes-video-v2.0",
        "prompt": "The person in the image slowly turns and smiles, gentle motion",
        "image": "https://example.com/portrait.jpg",
        "height": 768, "width": 1152, "num_frames": 81, "frame_rate": 24
    }
)
```

## Prompt 技巧

**文生视频公式**：主体 + 动作 + 场景 + 镜头运动 + 光照 + 风格

```
[Subject] + [Action] + [Scene] + [Camera] + [Lighting] + [Style]
```

- 描述具体运动，不只说静态内容
- 指定镜头语言：tracking / close-up / wide / aerial
- 用 `negative_prompt` 排除不想要的元素

## 任务状态

| 状态 | 含义 |
|------|------|
| `queued` | 排队中 |
| `in_progress` | 生成中 |
| `completed` | ✅ 完成，取 `remixed_from_video_id` |
| `failed` | ❌ 失败，查看 `error` |

## 运行测试

```bash
export AGNES_API_KEY="sk-your-key"
git clone https://github.com/ChenOneTo/agnes-video-gen.git
cd agnes-video-gen
cat SKILL.md  # 完整 API 参考
```

## 相关链接

- [Agnes AI 官网](https://agnes-ai.com)
- [API 文档](https://agnes-ai.com/doc/overview)
- [视频模型文档](https://agnes-ai.com/doc/agnes-video-v20)
- [注册平台](https://platform.agnes-ai.com)
- [完整 API 参考 (SKILL.md)](./SKILL.md)
- [图片生成 Skill](https://github.com/ChenOneTo/agnes-image-gen)

## 许可

MIT
