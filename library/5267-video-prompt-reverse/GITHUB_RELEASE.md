# 🎬 Video Prompt Reverse — 视频反推提示词工程师 v1.1.0

把任意视频（或一句想法）反推出**专业、可复现、能出惊艳效果**的 AI 视频提示词。
纯 Markdown、零代码，粘贴进任意支持长指令的 AI 工具即可用。

Turn any video into professional, reproducible, *stunning* AI video prompts.
Pure Markdown, zero code — paste into any long-instruction AI tool and go.

## 为什么不同 / Why it's different

开源的视频反推工具大多只回答"画面里有什么"（faithful reconstruction），
却不说"怎么动"、也不做"电影感升级"。Video Prompt Reverse 在还原同款之上，
额外叠了开源同类都没有的五层：

Most open-source reverse tools only describe *what's in the frame* — they stay silent
on *how it moves* and never upgrade to *cinematic*. We add five layers rivals lack:

- 🎬 **运动设计是一等维度** — 运镜 / 时序 / 主体运动 / 物理连续，视频惊艳的真正来源
  *Motion design is first-class* — the real source of "wow" in video.
- ✨ **惊艳增强层** — 电影感 / 赛博朋克 / 国风 / 14+ 风格 + 韦斯·安德森、王家卫等导演预设
  *Cinematic enhancement* — 14+ styles + director presets.
- 🚫 **视频专属负向词库** — morphing / flicker / 身份漂移 / 文字漂移等翻车模式的克星
  *Video-specific negatives* — kills the failure modes image negatives can't.
- 🔗 **一致性锚点 + 迭代优化回路** — 多镜头不崩；诊断矩阵 → 逐段重生 → 种子锁定 → 模型路由
  *Consistency anchors + iterate loop* — multi-shot safe; diagnose → rebirth → lock → route.
- 🛡️ **防深伪护栏（v1.1.0 新增）** — 内置真实人物/未成年保护，拒绝生成可识别真人深伪；负向词库同步拦截身份漂移，好用也不作恶
  *Anti-deepfake guardrails (new in v1.1.0)* — refuses identifiable real-person deepfakes; negatives also block identity drift.

## 平台覆盖 / Platforms (10+, China-first)

可灵 Kling · 海螺 Hailuo · 即梦 Jimeng · 智谱清影 CogVideoX · 通义万相 Wan ·
Sora · Runway · Veo 3 · Luma · Pika — 各平台原生控件映射（六轴 / Motion Brush / `[指令]`）。

## 30 秒上手 / Quick start

1. 上传视频（或描述想要的效果）
2. 说一句"赛博朋克风 / 电影大片感"
3. 复制提示词去任意视频工具跑；不满意直接说"运镜太晃 / 脸变了"，AI 自动修

Upload a video → say "cinematic" → copy the prompt. That's it.
