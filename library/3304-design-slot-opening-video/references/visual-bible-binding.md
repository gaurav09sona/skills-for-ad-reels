# Visual Bible 綁定契約

開場影片是產線第四階段：Frozen Plan → Concept Studio → Concept Release（Visual Lock）→ Production Run → 開場影片。任何會編譯 opening prompt 或實際生成影片的工作都必須綁定一個 `<game-root>`。

## 1. 前置閘門

開始前驗證，任一不過就輸出 planning-gap 並停止：

1. `visual-production/visual-bible.json` 存在、可解析，`schemaVersion` 為 `"2.0"`，且含 `themeId`、`style`、`palette`、`rules`、`conceptPaths`。
2. `manifest.json` 的 `visualBibleHash` 等於 bible 檔案 bytes 的 SHA-256；`planLockHash` 等於 `plan/plan-lock.json` bytes 的 SHA-256（該檔不存在時為空字串）。
3. manifest 所列素材檔案全部實際存在。

```json
{"status":"planning-gap","missing":["<file or field>"],"reason":"<why video production cannot proceed>"}
```

例外：純參考影片分析不需要 game-root。

紅線：不改玩法、不改機制參數、不發明 checklist 之外的素材或角色。

## 2. 風格注入分工

- visual bible 管身份：`style` 句必須逐字出現在每版 compiledPrompt 的**第一段**；`palette` 是唯一許可色域；`themeId` 進溯源與輸出檔名。
- 影片 skill 管構圖、注意力編排、色彩放置、節奏、鏡頭（design constitution 九條全部有效）。
- SKILL.md 與 jimeng spec 中的通用風格預設（bright premium commercial game CGI 等）只適用於未綁定的概念草稿；綁定模式下一律以 bible 的 `style` 句為準。
- bible `rules` 中與畫面表現相關者（如 reel frame 無烙印格線）適用於結尾 playable hero 畫面；與 PNG 交付格式相關者不適用於影片。

## 3. 參考圖選用

從 `assets/` 依固定優先序挑 3–6 張：

1. `logo`（branding）
2. `frame_reels`（frame）
3. `bg_base`（backgrounds）
4. 主要符號：`sym_h1`、`sym_wild`（存在時）
5. 視主題補 1–2 張（features、fx）

規則：只准 manifest 所列檔案；每張記錄 `checklistId` 與相對路徑。集合規則：direction 記錄全部選定參考圖；每版 prompt 的 `referenceChecklistIds` 與該版 log 紀錄必須相等（ID 層級）；所有版本 prompt 的聯集必須等於 direction 所記 ID 集合；所有 log 紀錄路徑的聯集必須等於 direction 所記路徑集合——同一 checklistId 的不同 variant 路徑也不得夾帶沒人用的。影片結尾的 playable hero 畫面必須由這些真實素材構成，prompt 以正向硬條件鎖定（例：`The final slot interface must be built from the provided frame, logo and symbols.`）。

## 4. `video-production/` 契約

```text
video-production/
├─ opening-direction.json
├─ opening-prompts.json
├─ generation-log.json
├─ raw/<promptId>.mp4
└─ videos/<themeId>-opening-<version>.mp4
```

三份 JSON 都必含 `schemaVersion: "1.0"` 與三個 hash（均為對應檔案 bytes 的 SHA-256 hex）：`planLockHash`（`plan/plan-lock.json` 存在時為其 SHA-256，否則空字串）、`visualBibleHash`（`visual-production/visual-bible.json`）、`manifestHash`（`manifest.json`）。

### opening-direction.json

必含 `themeId`（等於 bible）、`event`（自然語言完整因果事件，不含注意力標籤）、`attentionRoute`（事件成立後觀察到的注意力路線）、`referenceImages`（`[{"checklistId","path"}]`，非空）。

### opening-prompts.json

`prompts`（非空）每筆必含 `id`、`title`（中文題目）、`durationSeconds`、`aspectRatio`、`referenceChecklistIds`（非空，須為 direction 所記子集）、`compiledPrompt`（完整即夢格式英文提示詞：第一段逐字含 bible `style` 句、連續時間碼、`AUDIO:` 段、版本專屬 `No…` 段、正向物理轉場硬條件）。

預設交付：`durationSeconds: 8`，且同一事件出兩版 prompt——`aspectRatio` `16:9` 與 `9:16` 各一（各自編譯完整 prompt、各自生成與記錄）；規劃者明確指定時得增減。

### generation-log.json

`records`（非空）每筆必含 `promptId`、`actualPrompt`（必須等於該版 `compiledPrompt`）、`referenceImages`（相對路徑陣列，須為 direction 所記子集，且對回的 checklistId 集合必須等於該版 prompt 的 `referenceChecklistIds`）、`tool`（含實際 model_version）、`submitId`、`rawOutput`、`finalPath`、`regenerated`（布林）。

順序鐵律：prompt 先落盤才准送生成；實際送出文字若有變動，先回寫 `compiledPrompt` 再送，兩者永遠一致。

## 5. 生成指令

```powershell
dreamina multimodal2video --image <ref1> --image <ref2> ... `
  --prompt "<compiledPrompt>" --model_version seedance2.0mini --duration 8 --ratio 16:9 --video_resolution 720p
```

- 本地檔案自動上傳；預設模型 `seedance2.0mini`（解析度僅支援 720p）；seedance2.0 家族參考圖上限 9 張。
- 預設每個 opening 生成兩支：`--ratio 16:9` 與 `--ratio 9:16` 各一版、各 8 秒，對應各自的 prompt 版本與 log 紀錄。
- 送出後**立即**把 `submitId` 寫入 generation log（下載完成前就要落盤），再輪詢 `dreamina query_result --submit_id=<id>`，完成後下載到 `raw/`、複製定版到 `videos/`、補完 log 紀錄。
- 首次使用某模型若回 `AigcComplianceConfirmationRequired`：停止並列為人工決策點（需先在即夢 Web 端用該模型完成一次生成），不自動換模型。

## 6. 重生上限

每版最多一次定點重生。只有身份錯（不符 bible）、盤面不可讀、轉場斷裂、過暗不可讀才重生；美術偏好不重跑。重生記 `regenerated: true` 並保留兩次 attempt 紀錄。

## 7. 驗證

```powershell
python .agents/skills/design-slot-opening-video/scripts/validate_video_production.py <game-root>
```

Validator 只驗格式與溯源（hash、schema、provenance 欄位齊全、交叉引用、參考圖 bytes 對 manifest `sha256`、每筆 record 參考圖集合等於該版 prompt 宣告、direction ID 集合等於各版 prompt 聯集、direction 路徑集合等於各 record 路徑聯集、style 句在第一段逐字存在、`actualPrompt` 等於 `compiledPrompt`）；因果鏈、注意力交接、轉場物理仍由 skill 的 Validate before delivery 清單人工把關。
