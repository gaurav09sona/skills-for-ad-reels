---
summary: "ヘッドレスBlender Python(blender -b --python)バッチレンダーパイプラインのバージョン固定、--factory-startup隔離、Cycles/EEVEE GPUデバイス設定、AgX/ACES色管理固定、OpenEXR/PNG/MP4出力、欠番フレーム検査を監査します。"
use-when: "レンダーファーム用CLIスクリプトでBlenderバージョン未固定、--factory-startup漏れ、8bit PNGの誤った中間出力、exit 0後の欠番チェック欠如を点検するときに使います。"
not-for: "対話的なモデリングやスカルプト、実レンダーログや出力フレーム確認なしでの成功判定には向きません。"
sample-prompts:
  - "--factory-startupとバージョン固定がなく、線形EXR->AgX MP4ではなくデフォルト色変換で8bit PNGを書き出し、exit 0後の欠番検証を省くスクリプトを監査して"
  - "Cycles GPUデバイス選択、--python-exit-code 1、OpenEXR出力の色管理ロックを確認して"
---

# Blender Headless Batch Render Pipeline (JA catalog metadata)
