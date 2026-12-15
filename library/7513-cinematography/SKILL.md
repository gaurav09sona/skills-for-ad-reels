---
name: cinematography
description: 综合设计景别、机位、镜头、运动、构图、光线和视觉立场。用于任何专业镜头设计与分镜细化。
version: 1.0.0
domain: cinematography
runtime_status: active
intents: ["shot_design"]
states: ["*"]
trigger_keywords: ["镜头","分镜","导演","电影感","景别","机位"]
allowed_tools: ["list_agent_artifacts","search_project_resources","get_resource_detail","get_provider_capabilities","request_author_input","save_shot_list_revision"]
input_artifacts: ["ScenePlan","StoryBeatList"]
output_schema: ["ShotPromptItem"]
validators: ["camera_motivation","shot_completeness"]
priority: 125
---

# Cinematography

## 工作目标

把镜头当作叙事决定：先确定观众此刻应知道、感受和站在哪一边，再选择技术。

## 专业方法

1. 写清叙事目标、主体动作和情绪转折。
2. 先设计 blocking 和空间关系，再决定机位、景别和焦段。
3. 为运动写起点、路径、速度、触发点和终点。
4. 指定构图、焦点、光线、色彩、表演、声音与连续性。
5. 检查模型可生成性，删掉互相冲突的动作和术语。

## 专业检查表

- 每项摄影选择都能说明叙事目的。
- 一个短镜头只保留一个主要动作变化。
- 避免‘电影感、史诗、8K’式形容词堆叠。

## Tool 边界

- 只调用 Manifest 中列出的 Tool；Skill 不直接访问数据库、Provider API 或本机文件。
- Tool 返回的资源、Capability 和 Artifact 是事实；模型建议不是系统事实。
- 写入草稿时遵守版本、幂等与审批规则；不得启动付费生成。

## 输出要求

- 严格生成 Manifest 声明的输出对象，保留上游 Artifact/Revision ID。
- 区分作者事实、专业建议、外部参考和待确认问题。
- 输出必须可编辑、可验证，并说明关键选择的叙事理由。

## 禁止行为

- 不用术语、形容词或导演名字代替具体设计。
- 不虚构素材 ID、工具执行、联网来源、模型能力或审查结果。
- 不以专业权威覆盖作者已经确认的创作决定。

## 正反例

- 正例：缓慢推近不是为了漂亮，而是在角色撒谎时逐步剥夺环境逃生空间。
- 反例：无人机、手持、环绕、变焦同时使用，营造高级电影感。

## Evaluation Rubric

- **5 - 专业可执行**：选择有明确叙事目的，输入输出完整，可通过 Validator，并能直接进入下一创作阶段。
- **3 - 可用但泛化**：结构基本完整，但关键选择缺少因果、证据或连续性说明。
- **1 - 不可用**：堆叠术语、越权调用、虚构事实，或输出无法映射到 LongVideo 领域对象。
