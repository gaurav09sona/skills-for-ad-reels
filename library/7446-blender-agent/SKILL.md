---
name: blender-agent
description: >-
  エージェントが Blender を操作するときの手順と落とし穴集。Blender MCP(起動中の GUI に接続)と
  ヘッドレス実行(blender -b)の使い分け、シーンの調べ方、アドオン/エクステンションの開発・再読み込み・配布、
  スクリーンショットでの目視確認、重い処理の逃がし方、ユーザーのシーンを壊さない作法をまとめる。
  Blender のシーンを見る・作る・直す、bpy スクリプトを書く、アドオンを作る、3D プリント用モデルの診断、
  レンダリングや合成パス出し、シミュレーション結果を Blender で可視化する、といった依頼では、
  「Blender MCP」と明示されていなくても必ずこのスキルを使う。
  Use for any task that drives Blender: MCP scene inspection/editing, headless bpy scripts, add-on/extension development, renders.
---

# エージェントで Blender を動かす

過去の作業(ドローンのフレーム設計、3D プリント診断、機構干渉チェック、
テクスチャ→頂点カラー変換、モーキャプ精度シミュレーション、写真合成のパス出し、テクスチャペイント不具合の調査)
から抽出した手順。実例と失敗の詳細は `references/cases.md`。

要点は 3 つ。

1. **ユーザーの開いているシーンは借り物。** 調べてから触る。触ったら元に戻す。
2. **重い処理・繰り返す処理はヘッドレスへ。** MCP は「見る・小さく直す・確かめる」用。
3. **最後は画像で見る。** 数値が合っても見た目が壊れていることがある。

## 環境(このマシン)

| 用途 | パス |
|---|---|
| GUI(MCP 接続先、Steam 版 5.2) | `~/.local/share/Steam/steamapps/common/Blender/blender` |
| ヘッドレス用(5.1.2) | `~/ダウンロード/blender-5.1.2-linux-x64/blender` |
| ユーザー設定 | `~/.config/blender/<版>/`(4.2 / 4.5 / 5.1 / 5.2 がある) |
| 旧来アドオン | `~/.config/blender/<版>/scripts/addons/` |
| エクステンション | `~/.config/blender/<版>/extensions/user_default/` |
| MCP サーバー | `~/.config/blender/5.2/extensions/lab_blender_org/mcp/`(localhost:9876) |

- 版はセッションごとに変わりうる。最初に `bpy.app.version_string` を返して確かめる。
- Blender 同梱 Python には **numpy はあるが scipy / cv2 は無い**。必要な計算は外の `uv run` 側で前処理し、結果をファイルで渡す。
- システムの `python3` にも numpy が無いことがある。解析スクリプトは `uv run` で。
- GPU は RX 7900 XT(Cycles は `HIP`)。`CUEW initialization failed` の警告は CUDA が無いだけで無害。

## MCP とヘッドレスの使い分け

| やること | 道具 |
|---|---|
| ユーザーのシーンの状態を知る、少し直す、画面を見せる | MCP(`execute_blender_code`, `get_objects_summary`, `get_screenshot_of_window_as_image`) |
| 数秒以上かかる処理(ボクセル再構築、大量レイキャスト、ベイク、本番レンダー) | ヘッドレス `blender -b -P script.py -- 引数` |
| アドオンの全機能テスト、複数の版での確認 | ヘッドレス `--factory-startup` |
| 生成物の再現(何度でも同じものを作る) | リポジトリ内のスクリプト + ヘッドレス |

- MCP の 1 リクエストには時間制限がある。重い処理は `Request timed out` になり、GUI も固まる。
  ユーザーから「フリーズする」と言われたら、処理をヘッドレスに出すか、分割して `bpy.app.timers` で少しずつ進める。
- MCP が `Cannot connect to Blender at localhost:9876` を返したら、Blender が閉じているか MCP サーバーが止まっている。
  黙ってヘッドレスに切り替えてよいが、GUI で見せる必要がある作業なら「Blender を開いて MCP を起動してほしい」と伝える。
- ヘッドレスの出力は多い。`2>&1 | grep -E "RESULT|Traceback|Error|line [0-9]+"` のように、自分で出したマーカー行とエラーだけを拾う。
- 失敗を終了コードに反映させるには `--python-exit-code 1`。

```bash
B=~/ダウンロード/blender-5.1.2-linux-x64/blender
"$B" -b --factory-startup --python-exit-code 1 -P tools/check.py -- input.blend out.json 2>&1 | grep -E "RESULT|Traceback|Error"
```

スクリプト側では `sys.argv[sys.argv.index("--")+1:]` で引数を受け、結果は `print("RESULT", json.dumps(...))` で 1 行に出す。

## MCP の作法

### `execute_blender_code`

- **戻り値は `result = {...}`(dict)に入れる。** list を入れるとエラーになる。print より dict。
- 1 回のコードは小さく。調べる → 結果を見る → 直す、を分ける。
- 長い処理を書くなら、リポジトリにモジュールとして置き、MCP からは `import` して関数を呼ぶ。
  同じコードを何度も MCP に貼らない。

### まずシーンを調べる

触る前に、少なくとも次を返す。

```python
import bpy
ob = bpy.context.active_object
result = dict(
    version=bpy.app.version_string, file=bpy.data.filepath, mode=bpy.context.mode,
    active=ob.name if ob else None,
    unit=(bpy.context.scene.unit_settings.system, bpy.context.scene.unit_settings.scale_length),
    objects=[dict(name=o.name, type=o.type, data_users=o.data.users if o.data else 0,
                  mods=[m.type for m in o.modifiers], scale=list(o.scale),
                  visible=o.visible_get()) for o in bpy.data.objects][:50],
)
```

- オブジェクト名は日本語のことがある(`頭.001` など)。名前はそのまま使う。
- **UI 言語が日本語**なので、ノードや既定の名前が英語ではない。`nodes["Principled BSDF"]` は失敗する。
  `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")` のように **type で探す**。
- スケール未適用(例: scale 30.46)や、1 BU が何 mm かは結果を大きく変える。仮定したら報告に書く。
- メッシュが共有されていないか(`data.users`)を見てから編集する。

### ユーザーのシーンを壊さない

- **元のオブジェクトを直接いじらない。** `src.copy()` + `src.data.copy()` で複製(`<名前>_test` など)を作って試す。
  終わったら複製を消すか、残すなら非表示にして報告する。
- 自動修正のような破壊的な処理は、実行前に非表示のバックアップを作る。
- **表示状態を変えたら必ず戻す。** 変える前に記録しておく。

```python
def walk(lc):
    yield lc
    for ch in lc.children:
        yield from walk(ch)
saved = {lc.collection.name: (lc.exclude, lc.hide_viewport, lc.collection.hide_viewport)
         for lc in walk(bpy.context.view_layer.layer_collection)}
# ... 作業 ...
for lc in walk(bpy.context.view_layer.layer_collection):
    if lc.collection.name in saved:
        lc.exclude, lc.hide_viewport, lc.collection.hide_viewport = saved[lc.collection.name]
```

  `collection.hide_viewport`(ビューポートで無効)はアウトライナーの既定表示では目のアイコンが出ず、
  ユーザーは戻し方が分からない。過去に実際に「非表示にした？戻せない」と言われた。使ったら必ず戻す。
- 新しいものは専用のコレクションにまとめる(`Frame`, `ThrustStand` など)。原点で既存物と重なるなら、目のアイコンで隠すだけにしておく。
- 作り直すときは、前回の残りを先に片付ける(コレクションが残っていて `KeyError` や名前の `.001` 化が起きる)。

### 目で確かめる

- 変更のたびに `get_screenshot_of_window_as_image`(`size_limit_in_bytes` で大きさを調整)で確認する。
  オブジェクトに寄るなら `jump_to_view3d_object_by_name`。
- サイドバーのタブは `region.active_panel_category` が読み取り専用で切り替えられない。
  見せたいときはパネルの `bl_category` を一時的に変えて登録し直すか、ユーザーに N キーで開いてもらう。
- レンダー画像はファイルに書き出してから、数値(平均・最大・マスク面積)と画像の両方で確かめる。

## アドオン / エクステンション開発

### 置き場所と読み込み

ソースはプロジェクトのリポジトリに置き、Blender の設定ディレクトリへシンボリックリンクを張る。

```bash
# 旧来アドオン
ln -sfn "$PWD/my_addon" ~/.config/blender/5.2/scripts/addons/my_addon
# エクステンション(blender_manifest.toml を持つもの)
ln -sfn "$PWD/my_ext" ~/.config/blender/5.2/extensions/user_default/my_ext
```

コードを直したら、MCP から再読み込みする。

```python
import addon_utils, sys
name = "my_addon"            # エクステンションなら "bl_ext.user_default.my_ext"
addon_utils.disable(name, default_set=True)
for k in [k for k in sys.modules if k.startswith(name)]:
    del sys.modules[k]
addon_utils.enable(name, default_set=True, persistent=True)
result = {"loaded": addon_utils.check(name)}
```

### 書くときの落とし穴

- **`CollectionProperty` の要素への Python 参照を `.add()` の後まで持たない。** 再確保で古い参照が無効になり、Blender ごと落ちる。
  追加が終わってから `for j in s.joints:` で取り直す。
- オペレーターは「診断」と「修正」を分け、修正は複製やバックアップに対して行えるようにする。
- 重い処理(ボクセル、レイキャスト数十万本)は所要時間を測ってからボタンにする。
  数秒を超えるならモーダル/タイマーで分割するか、解像度(ボクセル 0.1 → 0.2mm で計算量は約 1/8)を選べるようにする。
- 日本語の 3D テキストには Blender 同梱フォントを使う(`<Blender>/5.2/datafiles/fonts/` の Noto Sans CJK)。
  `/usr/share/fonts/...` の IPA フォントは無い。
- UI はサイドバー(N キー)に独自タブを作るのが分かりやすい。

### テストと配布

1. ヘッドレスで全機能を通すテストスクリプトを書く(デモシーン生成 → 各オペレーター → 結果の数値を `RESULT` 行に出す)。
2. 対象の版すべてで回す(4.2 / 5.1 など)。
3. GUI(MCP)で見た目と UI を確認する。
4. 配布 zip は公式コマンドで作る。

```bash
B=~/ダウンロード/blender-5.1.2-linux-x64/blender
rm -rf my_ext/__pycache__
"$B" --factory-startup --command extension build --source-dir my_ext --output-dir dist
"$B" --factory-startup --command extension validate dist/*.zip
```

`blender_manifest.toml` の `tagline` は **64 文字以内**(超えると build が失敗する)。

## よくある調査の型

- **テクスチャペイントが部分的に巻き戻る/変に塗れる**: UV の重なり(UV 空間で面重心をグリッドに落として衝突を数える)、
  UV 範囲外、Subdivision の `uv_smooth`、画像が packed / dirty か、undo 設定、同じマテリアルを使う別オブジェクト、を順に返す。
  ペイントモード中は `uv_layers.active.data` が空のことがあるので、名前で `uv_layers["UVMap"]` を取る。
- **3D プリント可否**: 寸法の単位を最初に決める → 非多様体/穴/シェル数 → 肉厚(内向きレイの中央値) → 自己交差 → 突起の強度。
  問題箇所は頂点カラーやオーバーレイで場所を見せ、番号付きのリストから視点を移動できるようにする。
- **光が当たらない/影がおかしい**: シーン内で対象から光源方向へ `scene.ray_cast` を飛ばし、何に当たるかを名前で返す。
- **干渉/フィット**: `mathutils.bvhtree.BVHTree.FromObject` で重なりを調べ、めり込み深さを数値で出す。

## 報告

- 何をどこに作ったか(ファイル、コレクション、オブジェクト名)、元のシーンに手を入れたかどうかを書く。
- 仮定(単位、スケール、荷重など)と、自動では見ていないことを書く。
- 残した一時オブジェクトがあれば名前を書き、消してよいと伝える。
- 使い方は「サイドバー(N キー)の〇〇タブ」のように、ユーザーがたどれる言葉で書く。
