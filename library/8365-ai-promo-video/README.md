# AI Promo Video Skill | AI 宣传片视频 Skill

<!-- techdou-show:begin -->

[English](README.en.md)

![AI Promo Video Skill 项目配图](.github/readme/techdou-show.webp)

<!-- techdou-show:end -->

为 AI 宣传片准备模型调研、宣传文案、口播稿和逐镜头提示词。产物保存在项目文档里，供编导、剪辑或后续执行工具使用。

## 适用场景

可以从零规划品牌片、产品宣传片或数字人口播，也可以只做其中一环。按项目的受众、品牌语气和实际素材填模板。模板里的例子用于说明结构。

## 工作流和产物

| 阶段 | 产物 | 模板与参考 |
| --- | --- | --- |
| 模型调研 | 核对能力、提示词写法、接口、费用和限制，写入 `docs/promo/00-{model-slug}-调研报告.md` | [调研报告模板](references/research-template.md) |
| 宣传文案 | 整理定位、卖点、主要叙事和行动引导，写入 `docs/promo/01-宣传文案.md` | [文案模板](assets/copy-template.md) |
| 口播稿 | 按渠道准备所需时长，标注停顿、重音和画面对应关系，写入 `docs/promo/02-口播稿.md` | [口播稿模板](assets/voiceover-template.md)、[语音分段 JSON 模板](assets/segments-template.json) |
| 逐镜头提示词 | 按选定模型的写法为每个镜头准备提示词和生成参数，写入 `docs/promo/03-{model}-视频prompt.md` | [镜头提示词模板](references/shot-prompt-template.md)、[Seedance 指南](references/seedance-guide.md) |

完整流程结束后，在 `docs/promo/README.md` 汇总产物、执行顺序、预算和待确认项。调研引用官方资料或可复核的原始来源，账户可用性和未确认的参数标为待核实。

## 使用和交接

将仓库放入 Agent 支持的 skills 目录，让 Agent 按 [SKILL.md](SKILL.md) 选择对应阶段。宣传片规划阶段的交付物是文档。生成图片、语音、数字人或视频时，按[执行交接说明](SKILL.md#hand-off-to-execution-skills)选用相应工具，并核对该工具的权限、素材上传和费用要求。

例如：“帮我写一版三十秒的工具宣传片旁白，再给出逐镜头的视频生成提示词。”

## 许可

[MIT](LICENSE)
