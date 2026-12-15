# 工程与交接检查

## 当前正片如何运行

- `src/Root.tsx` 通过 `staticFile` 在 `calculateMetadata` 探测资源并缓存结果，缺失时用公开示例数据或占位画面。继续使用这条加载路径，避免在源码中静态导入私有资产。
- `RenaiNouFull` 以帧号和真实时间切换 `acts/Act*Pop.tsx`，由 `PopGraphics.tsx` 提供差分、转场、弹字、纸纹和贴纸。旧分镜清单、`ShotStage` 和 `ShaderStage` 仍可作为历史架构参考，定位现行正片问题时从实际合成调用链开始。
- 保持动画可由当前帧独立计算。纸纹用静态缓存。参与旋转的底图按最大角度验覆盖。透明抠底用 `normal`，白底线稿才考虑 `multiply`。
- Python/FFmpeg 负责离线分析、对齐和预处理。仓库的 `scripts/` 是执行入口；`prepare_assets.py --check` 主要校验历史分镜清单，正片的 Pop 资产以 `Root.tsx` 注册与各幕引用为准。

## 交接验收

- Git 中保存规则、工作区技能、源码、脚本、脱敏节拍参考和示例数据。原曲、原画、歌词、缓存与导出走离线交接。
- 裸克隆验证占位预览；完整成片验收验证本地资源确已加载。两种结果都要与实际运行模式对应。
- 字幕改动更新 `materials/lyrics/` 中的源文件后重跑 `scripts/sync_public_data.py`，避免下次同步覆盖临时修改。
- 交接前跑 `npm run typecheck`、`npm test`，按改动抽渲染，并说明测试、打包、导出或发布的实际状态。
