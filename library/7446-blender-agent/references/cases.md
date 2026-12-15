# 過去の Blender 作業の記録

SKILL.md の根拠になった作業。プロジェクトはすべて `~/work/` の下。

## モーキャプ精度シミュレーション(kougaku_mocap)

- Mixamo の FBX を Blender で読み、関節のワールド座標を `tools/blender_dump_joints.py` で npz に書き出して、外の Python で解析。
- 作り直しで前回のコレクション `GroundTruth` が残っていて `KeyError`。先に片付けてから作る。
- UI が日本語のため `nodes["Principled BSDF"]` が見つからない。ノードは type で探す。
- `/usr/share/fonts` の日本語フォントは無かった。同梱フォントを使う。

## ドローンのフレーム設計(drone)

- KiCad の基板寸法に合わせて、3D プリント用フレームを MCP で設計。M2 ネジ穴・受け、バッテリーの裏面配置、推力測定台も作成。
- 推力測定台を確認するとき `Frame` / `PCB_ref` / `Fit_ref` を `collection.hide_viewport` で無効にしたまま戻さず、
  ユーザーが「非表示にした？戻せない」。表示状態の保存と復元を必須にした理由。
- 途中で Blender が閉じられ `Cannot connect to Blender at localhost:9876`。ヘッドレス `--factory-startup --python frame/headless_check.py` に切り替え、`HEADLESS_RESULT` 行で結果を受けた。
- 実物(モーター)が届いてから寸法を合わせ直した。「印刷の都合上ピッタリとは限らない」ので、クリアランスはパラメーターにしておく。

## 3D プリント診断アドオン(Blender_Sindan)

- `print3d_jlc_diag` を `scripts/addons/` にリンクし、`addon_utils.disable` → `sys.modules` 掃除 → `enable` で再読み込みを繰り返した。
- Mesh_0 は直接触らず `Mesh_0_PDtest` の複製で自動修正を試した。
- ボクセル再構築(0.1mm)を MCP から呼んで `Request timed out`。ユーザーからも「自動修正が重くてフリーズ」。
  重い処理は MCP で同期実行しない、解像度を選べるようにする。
- エクスポート先ディレクトリを作らずに書き出して `FileNotFoundError`。出力前に `os.makedirs`。
- 1 BU = 1mm の仮定、スケール未適用(30.46)を報告に明記した。

## 機構干渉チェック MechFit(Blender_Sim)

- ロボットアームの関節・スイープ・IK・トルク・ギア噛み合いのアドオン。
- `CollectionProperty` に `.add()` しながら前の要素の参照を持っていてクラッシュ。追加後に取り直す。
- ヘッドレスの 4.2 と 5.1 で全機能を通し、GUI の 5.2 で干渉の赤表示と UI を確認。
- `extension build` が `tagline` 64 文字超過で失敗。

## テクスチャ → 頂点カラー(Blender-Tex-Vertex)

- MCP でシーンを確認 → Mesh_0 の一時コピーで変換を試す(約 4 秒) → アドオン化、の順。本体には触れていない。

## テクスチャペイントが部分的に巻き戻る(tapo)

- 設定・画像・UV・モディファイア・undo を dict で一括取得して調べた。
- ペイントモード中に `uv_layers.active.data` が空で `IndexError`。名前で取り直した。
- UV 重なり(面重心のグリッド衝突 8 件)、Subdivision の `uv_smooth`、seam_bleed などを確認。

## 写真合成のパス出し(time-slip-photo)

- `blender -b -P src/blender_scene.py -- --quick` で確認用(32spp)、本番(256spp)を切り替え。`run.sh` で前処理(uv)→ Blender → 合成を一括。
- Blender 内に cv2 が無いので距離変換は前処理側で計算して渡した。
- 「人物に日が当たらない」を、人物表面から太陽方向へ `ray_cast` して遮蔽物の名前を出して特定した。
