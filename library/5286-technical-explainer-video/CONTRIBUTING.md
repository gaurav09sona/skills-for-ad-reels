# Contributing

欢迎提交问题、文档修正和改进建议。

修改时请遵守以下原则：

- 不要把单个视频项目的主题、素材或本机路径写进通用 Skill。
- 新增要求应源于可复现的问题，避免把个人风格偏好变成硬性规则。
- 若修改 `scripts/`，请运行相应脚本的 `--help` 或最小功能测试。
- 若修改 Skill 结构或 YAML frontmatter，请运行 `quick_validate.py`。
- 涉及布局规则时，请同时更新相关参考文档和可执行断言，避免规范与工具不一致。
- 不要提交渲染缓存、大型视频、音频、临时帧或 Python 字节码。

提交前建议执行：

```bash
python /path/to/skill-creator/scripts/quick_validate.py .
python -m compileall -q scripts
```

