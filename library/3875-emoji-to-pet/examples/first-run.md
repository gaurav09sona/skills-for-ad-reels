# 第一次运行 / First run

这个示例只验证准备阶段。它不会生成、导入或安装图片，也不会假定你已经确认角色。

This walkthrough verifies preparation only. It does not generate, import or install images, or assume character approval.

## 1. 准备 / Prepare

在仓库根目录运行；选择一个不存在的输出目录：

Run from the repository root, using an output directory that does not exist:

```bash
python3 scripts/prepare_run.py \
  --name "My Parrot" --seed "A calm parrot desktop companion" \
  --output ./my-parrot-run
```

预期输出 / Expected output:

```text
Prepared text prompts and pending journal. No images generated.
```

## 2. 核对 / Inspect

```bash
python3 -m json.tool ./my-parrot-run/run.json
```

应有 `target: legacy-8x9`，base 与九行动作均为 `pending`，source 为空，`rights` 为 `unconfirmed`。`prompts/` 应有 10 个 Markdown 文件，没有 PNG 或 WebP。

Expect `target: legacy-8x9`, a pending base and nine pending rows, null sources, and `rights: unconfirmed`. The prompts directory contains ten Markdown files, with no PNG or WebP output.

## 3. 交回角色图 / Return the base image

先把参考交给 agent 检查，再完善 `prompts/00-base.md`。在 ChatGPT 网页端附参考生成角色底图，保存原始 PNG。将实际文件路径交给 Codex，要求检查完整身体、身份一致性和参考来源，然后记录你的角色选择。

Have the agent inspect the reference and refine `prompts/00-base.md`. Generate the base in ChatGPT on the web with the reference attached, then return the original PNG path. Ask Codex to inspect whole-body coverage, identity and provenance before recording your choice.

**不要因为拿到一张图片就把所有阶段设为 passed。** 图片身份未确认时，不继续批量生成动作。

Do not mark all phases passed because one image exists. Approve the identity before generating animation rows.

## 4. 按行继续 / Continue row by row

每次附已确认角色图，按对应提示词生成一行动作并交回原始 PNG。缺帧、裁切或角色变化保留为待修复；不要用重复帧凑数。`running` 表示工作反馈，和 `running-right` / `running-left` 的定向移动不同。

Attach the approved character to every request. Return one original animation strip at a time. Missing poses, cropping and identity drift remain unresolved; do not duplicate frames to fill gaps. `running` means focused work, distinct from directional movement.

加工依赖、预览与安装验证的下一步见 [验证与导出](../references/validation-and-export.md)。如果缺少实际加工工具，继续维护任务记录并明确缺口。

See [validation and export](../references/validation-and-export.md) for processing, preview and runtime checks. If a processing tool is unavailable, keep the journal resumable and name the missing capability.

## 5. 验证防覆盖 / Verify overwrite protection

再次运行第 1 步的同一命令，脚本应退出为 2，并提示：

Run the same command again. It should exit with code 2 and report:

```text
Output exists; choose a new directory. Existing runs are protected.
```

这是预期保护，不是需要删除目录才能修复的错误。继续已有任务应读取其 `run.json`。

This is expected protection, not a request to delete your work. Resume by reading the existing `run.json`.
