---
name: orchestor-social-vertical-video
description: >-
  既存の動画やアイデアから、Reels、TikTok、YouTube Shorts 向けの縦型動画を仕上げます。
  使う場面: "turn this into a Reel", "make a TikTok cut", "make a YouTube Short", "vertical social edit", "captioned portrait video for social", "横長動画をリールに", "縦型ショート動画".
  組み合わせ: orchestor-video-edit (切り出し、リフレーム、字幕)、orchestor-generate (縦型素材)、orchestor-video-timeline (編集).
  使わない場面: リサイズやリフレームのみ (orchestor-video-edit)、単独の映像素材 (orchestor-generate)、ナレーションのみ (orchestor-text-to-speech).
version: 1.0.1
license: MIT
metadata:
  version: 1.0.1
argument-hint: "<動画またはアイデア> [Reels、TikTok、Shorts] [尺]"
allowed-tools: Bash
---

# Orchestor SNS 向け縦型動画

冒頭で内容が伝わり、字幕が読みやすく、カットが変わっても被写体を見失わない 9:16 の MP4 を仕上げます。素材の意味や承認済みの商品情報を維持します。正確な文言は編集で重ね、配信先の画面表示と重ならないことを確認します。

## 早見表

| 入力 | コマンド | 確認事項 |
| --- | --- | --- |
| 横長動画 | `orc video trim` の後に `luma-ray-3.2-reframe` で `orc video generate` | 元素材から各カットを切り出し、リフレームの入力を 10 秒以内にします。 |
| 縦長動画 | 選んだカットを再利用 | 配信先の画面表示と重なるか確認してから編集を決めます。 |
| アイデア | 9:16 で `orc video generate` | 最初のフレームから縦型の構図で作ります。 |
| 元動画の発話と任意の BGM | `orc video audio-detach`、必要に応じて `orc music generate-default` | 元の発話とカットの境界を合わせます。 |
| 完成した編集 | `orc timeline plan`、`orc timeline render`、字幕 | 配信先ごとにスマートフォン相当の大きさで確認します。 |

## 手順

1. **準備。** [セットアップ](references/core-setup.md)を読み、ワークスペースを確認します。利用できる MCP ツールか CLI を選びます。**確認** — 必要な操作を利用できます。
2. **要件確認。** 元素材、依頼内容、決定済みの条件を先に確認します。未確定の点を 1 回、最大 4 問で聞き、各問に 2〜4 個の選択肢と推奨案を添えます。無人実行では仮定を記録します。配信先が未定なら共通の 9:16 仕様を使い、確認が必要な配信先を記録します。**確認** — 使用できる素材かアイデア、配信先、必要な利用許可があります。
3. **計画。** 配信先、目標尺、元素材の範囲、カット順、冒頭で見せるもの、字幕、音楽を表にします。[配信先のガイド](references/platforms.md)で、画面表示に隠れない範囲を決めます。成果や最初の重要な動作が 3 秒以内に伝わるよう、冒頭の映像と必要な文字を具体的に書きます。元素材が未確認なら、完成品を先に見せるなどの案を記し、元素材の時刻は未確定とします。長尺素材は見どころを選んでから横長のカットを切り出します。リフレームや動画生成のモデルを `orc video models get` で確認します。**確認** — 各カット、冒頭、納品物が要件に沿っています。
4. **費用確認。** 必要な切り出しと音声抽出、解像度別のリフレームまたは縦型素材の生成、任意の BGM、必要な文字起こし、字幕、レンダリングを合算します。サービスの字幕は最低 60 秒分、手元での字幕追加は Orchestor の費用を 0 とします。リフレーム、新規カット、サービスの字幕は `orc video models get <model> --json` の `data.model.pricing` で設定に合う単価を確認し、課金対象の尺を掛けます。カタログに単価がなければ、ワークスペースの課金単位で確認済みの操作別料金を使います。承認を求める前に、予定尺と仮の素材 URL を `orc timeline plan --stdin --json` に渡します。`estimated_credits` または `estimated_usd` をレンダリング費用とし、レンダリング前に実素材で再確認します。件数、単価、小計、総クレジット、分かれば所要時間を示します。素材の実測後に再確認し、必要な単価が不明なら保留します。承認済みの場合を除き、全体予算の承認を 1 回得ます。無人実行には総額をカバーする予算が必要です。**確認** — 配信先別の書き出しを含む必須工程が予算内に収まります。
5. **制作。** 長い素材はリフレーム前に切り出します。最初のカットで被写体と画面表示の間隔を確認してから残りを処理します。新規素材は最初から縦型で作ります。対応するコマンドでは `--wait` とリクエストごとの `--idempotency-key` を使い、1 回ずつ送信します。ジョブを記録し、待機が途切れたら元の ID で再開します。**確認** — カットと対応する音声を確認し、時刻を記録しています。
6. **検品と修正。** [検品基準](references/qa-rubric.md)に沿って、カット、字幕の位置、構図から修正します。1 回に 1 項目を変え、残額を確認し、3 回で打ち切ります。失敗したジョブを別モデルで試す前に同意を得ます。**確認** — 残る不備を記録しています。
7. **編集。** 指定がなければ[制作手順](references/workflow.md)に沿って 1080 × 1920、30 fps でレンダリングします。尺とカットを確定してから、校正済みの字幕を載せます。配信先ごとの画面表示を重ね、スマートフォン相当の大きさで冒頭 3 秒を無音と音ありで確認します。すべてに合格した場合は共通ファイルを使えます。**確認** — 各ファイルが再生でき、記載した配信先の基準に合格しています。
8. **納品。** 配信先ごとに下記の書式で返します。**確認** — 各リンクに実測した寸法と尺、字幕の状態、注意点を示しています。

## コマンドの指定方法

ローカルの MP4 には、実際のバイト数とファイル名を指定して `orc files upload-url create --content-type video/mp4 --size-bytes BYTES --filename FILE --json` を使います。[素材の準備](references/core-media-inputs.md) に従ってファイルを転送し、返された `public_url` を使います。

`orc timeline plan --stdin --json < timeline.json` と `orc timeline render --stdin --json < timeline.json` に同じプログラムを渡します。`orc jobs status JOB_ID --json` でレンダーを追跡し、`orc jobs result JOB_ID --json` で取得します。

実例は[制作手順](references/workflow.md)にあります。`--dry-run` では送信内容を確認できます。料金は表示されません。切り出し、音声抽出、文字起こし、任意の BGM には専用単価を使います。

| 工程 | コマンドの指定 |
| --- | --- |
| 切り出し | `orc video trim --video-url MASTER_URL --start IN --end OUT --precision exact --audio keep --json` |
| リフレーム | `orc video generate --model luma-ray-3.2-reframe --video-url SELECT_URL --aspect-ratio 9:16 --resolution 1080p --prompt PROMPT --wait --idempotency-key KEY` |
| 生成 | `orc video generate --model MODEL --prompt PROMPT --aspect-ratio 9:16 --duration-seconds N --wait --idempotency-key KEY` |
| 発話を残す | `orc video audio-detach --video-url SELECT_URL --export-format wav --json`。文字起こしが必要なら `orc stt transcribe --audio-url AUDIO_URL --idempotency-key KEY --json` を使います。 |
| レンダリング | 寸法とフレームレートを含む同じ JSON を `orc timeline plan --stdin --json` と `orc timeline render --stdin --json` に渡します。 |
| 字幕 | `orc video generate --model veed-subtitles --video-url CUT_URL --duration-seconds N --captions 'JSON' --wait --idempotency-key KEY`。字幕の JSON に `style`、`position`、校正済みの `srt` を含めます。余白を細かく指定する場合は、手元の字幕対応エディターを使います。 |

切り出し、音声抽出、文字起こし、タイムラインのレンダリングには CLI の `--wait` がありません。ジョブ ID で追跡します。

## 確認する選択肢

| 未確定の点 | 選択肢 |
| --- | --- |
| 配信先 | **推奨**は指定された配信先です。未定なら Reels、TikTok、Shorts、または 3 つの配信先で確認する共通版を提案します。 |
| 素材 | **推奨**は最も高画質な元動画です。新規制作にはアイデアか承認済みの絵コンテを使います。 |
| 尺 | **推奨**はひとつの題材を扱う 15〜30 秒です。さらに短い構成や、配信先ごとに指定された尺も選べます。 |
| 音声 | **推奨**は発話を残して字幕を付けることです。利用許可のある歌声なしの曲や、文字で伝える無音版も選べます。 |

## 納品

依頼者の言語を使い、ID とフラグの表記を保ちます。配信先、実測尺、ピクセル寸法、字幕の状態、プレビュー確認の結果を示します。全体の成果物一覧、見積額と実績額、未解決の点がある場合は次に試す修正を添えます。

```text
**<配信先と成果物> × n** — <URL>
- モデル <ID> · 費用 <クレジット数> · ジョブ <ID>
- 合格した確認項目 <項目>
- 残る不備 <不備またはなし>
```

## エラー

| 問題 | 対応 |
| --- | --- |
| 横長素材がリフレームの上限を超える | カットの境界で切り、各素材を実測して新しい件数で見積もります。 |
| リフレームで被写体や必須の文字が切れる | 元素材の範囲や構図を見直します。全体が必要なら、余白を使って元の画面を収める案を示します。 |
| 字幕が画面表示に隠れる | 字幕を移動し、該当する配信先の版を再確認します。 |
| モデルが利用できない、または `402` | 有料作業を止め、合格済みの素材を保管して原因を伝えます。 |

共通のエラーは[対処方法](references/core-errors.md)を参照してください。

## よくあるミス

- 配信先別の版を、別の配信先向けに字幕を焼き込んだ動画から作る。
- 見どころの前にタイトル画面を置く。
- リフレーム結果に元の音声が保たれていると決めつける。
- 配信先の画面表示を隠した大画面だけで字幕を確認する。

## 参照

- 接続前に読む。[セットアップ](references/core-setup.md)
- ジョブを追跡、復旧する前に読む。[ジョブ](references/core-jobs.md)
- 見積もりや支払いの前に読む。[費用](references/core-cost.md)
- ファイルや URL を渡す前に読む。[メディア入力](references/core-media-inputs.md)
- 共通のエラーに対処する前に読む。[対処方法](references/core-errors.md)
- カット選定、見積もり、制作の前に読む。[制作手順](references/workflow.md)
- 尺と文字の位置を選ぶ前に読む。[配信先のガイド](references/platforms.md)
- 書き出しを確認する前に読む。[検品基準](references/qa-rubric.md)
