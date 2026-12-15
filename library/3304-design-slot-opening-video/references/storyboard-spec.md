# 六秒故事板規格

## 1. 用途

把已確認的注意力編排稿轉成可拍、可生成、可檢查的 6 秒分鏡與單張故事板圖片。版式固定只為溝通時間與連續性，不規定故事內容或注意力順序。

## 2. 預設版式

- 畫幅：16:9 橫版。
- 總時長：6 秒。
- 格數：3 行 × 4 列，共 12 格。
- 每格代表 0.5 秒：`0.0–0.5s` 至 `5.5–6.0s`。
- 頂部：主標題；右上標示 `總時長6秒｜視覺風格｜聲音設定`。
- 每格：編號 01–12、時間碼、畫面與簡短中文說明。
- 箭頭：紅色標示主要角色／生物運動，青色標示互動物件／能量，黃色標示鏡頭／機關；若題材需要可重新定義，並在底部寫圖例。
- 最後一格：可遊玩的 Hero 畫面，仍保留轉輪、粒子、衣袍、能量或角色的運動餘波。

若使用者指定其他時長，不要盲目保留 12 格。根據可讀 Beat 與交付需求重新決定格數與時間跨度。

## 3. 逐格描述內容

每格以連續影片為前提，寫清楚：

1. 當下最重要的可見變化。
2. 角色、物件、能量或環境正在做的事。
3. 景別、角度與必要的鏡頭運動。
4. 速度狀態：加速、減速、急停、錯拍、反彈、懸停或釋放。
5. 受力、材質、碰撞或機關回饋。
6. 這一拍如何造成下一拍。
7. 哪個元素將被 Slot 承接。

不要把這七項做成畫面上的七欄；它們是寫作檢查。

## 4. 短促第三注意力的分鏡表示

第三注意力可能短於一格。不要因為每格代表 0.5 秒，就把幾個影格的反應拉長成完整半秒。

可採用：

- 在某格說明中標記實際微拍，例如 `格內約 0.20s：龍短暫瞪眼，隨即噴嚏`。
- 用一格捕捉最可讀的表情峰值，但在 Seedance 時間碼中保留更精確時長。
- 在畫面角落加入小型表情插圖／inset，僅在不破壞 12 格連續閱讀時使用。

必須同時看得出前因與回交，不能只生成一張孤立表情肖像。

## 5. 構圖與連續性

- 依事件需要改變特寫、全身、俯拍、低角度、側追、環繞與正面 Hero 畫面。
- 不要為了「每格不同角度」而隨機跳軸。切鏡要改善焦點交接、空間理解或打擊節奏。
- 保持角色外型、道具形狀、光線方向、運動方向與空間位置連續。
- 避免 12 格全部中央構圖、Dolly In、同一景別或同一受力方式。
- 避免每格都是獨立漂亮插畫，卻無法推斷中間運動。

## 6. 逐格文字格式

```markdown
## 01（0.0–0.5s）｜簡短動作標題

畫面與動作：...
鏡頭與速度：...
受力／材質：...
連續性：這一拍造成...
聲音：...
```

也可使用表格，但長動作描述通常以逐格段落更清楚。

## 7. 單張故事板圖片提示詞

圖片生成提示詞依下列順序撰寫：

1. 資產類型：`professional director storyboard sheet`。
2. 整體版式：16:9、3×4、12 格、閱讀順序、邊框與留白。
3. 標題、右上資訊、時間碼、格號、中文短註與底部圖例。
4. 全片視覺方向、亮度、色彩、材質與角色一致性。
5. 先說明全片事件因果與連續性，禁止十二張無關插畫。
6. 逐格提供確切動作、構圖、鏡頭、箭頭與承接。
7. 最後加入品質限制。

### 提示詞骨架

```text
Create one polished DIRECTOR STORYBOARD SHEET as a single 16:9 landscape image.

ASSET TYPE: professional game cinematic storyboard presentation board for a 6-second slot-game opening.
TITLE: “...”
TOP RIGHT: “總時長6秒｜...｜...”
LAYOUT: exactly 3 rows × 4 columns, exactly 12 panels, left-to-right and top-to-bottom...

VISUAL DIRECTION: bright premium commercial slot-game CGI...
CONTINUITY: same character, object, environment and light direction across all panels...
EVENT LOGIC: describe the complete causal event before listing panels; do not label attention slots.

01 (0.0–0.5s), caption “...” — ...
...
12 (5.5–6.0s), caption “遊戲啟動” — ...

QUALITY CONTROL: exactly 12 panels; continuous causality; varied but motivated camera angles; legible numbers, time codes, captions and arrows; no duplicate panels; no unrelated hard cut; no dark grading.
```

## 8. 圖片生成後檢查

- 是否正好 12 格且順序清楚？
- 編號與時間碼是否完整？
- 同一角色／物件是否跨格一致？
- 每次運動方向能否追蹤？
- 短促反應是否由前一格造成並通往下一格？
- Slot 是否由前面的物件與動作形成？
- 最後是否是明亮、可讀、可遊玩的畫面？

生成模型可能誤寫文字。若概念與畫面正確但標籤有錯，說明限制並視需要以設計工具補字；不要假裝文字完全正確。

## 9. 格式驗證

保存逐格 Markdown 後執行：

```powershell
python scripts/validate_storyboard_spec.py storyboard.md
```

腳本只驗證格數、編號、時間覆蓋與最終遊戲狀態關鍵詞；因果、注意力與美感仍需人工判斷。

