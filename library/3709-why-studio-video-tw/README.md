# why-studio-video-tw

[中文說明](#中文說明) ｜ [English](#english)

## 中文說明

這是一個 Claude Skill，用來製作約 3 分鐘、16:9、1080p 的 AI 火柴人解說影片，配上**台灣華語**旁白、逐字亮起的字幕與關鍵字動畫。它是 `ai2cash-why-studio:make-video` 的台灣華語版。

### 完成後會拿到

- 成品 MP4（含台灣華語旁白、字幕、關鍵字動畫）
- 縮圖（1280×720）
- 發布資訊包 `publish.md`：3 個問句標題、3 組縮圖文字、含章節與來源的影片說明、15 個標籤、置頂留言

### 影片製作流程圖

```mermaid
flowchart TD
    START(["輸入主題或講義"]) --> S1["階段 1：主題與查證<br/>主題改寫成問句，逐一查證數字、人名、日期、引言<br/>產出 topic.md、facts.md"]
    S1 --> S2["階段 2：腳本<br/>13 段式結構、23 個鏡頭，每鏡頭約 30–45 個中文字<br/>分字幕版與口說版"]
    S2 --> S3["階段 3：角色設定<br/>3–6 個有短名字的角色"]
    S3 --> S4["階段 4：影片提示詞<br/>每鏡頭 2–3 個分鏡，上方約 20% 留白給疊圖"]
    S4 --> S5["階段 5：旁白與對齊<br/>Google AI Studio TTS（Sulafat）一次錄完<br/>faster-whisper 逐字對齊，產出 timing.json"]
    S5 --> Q5{"有鏡頭旁白<br/>超過約 10 秒？"}
    Q5 -- "是：縮短文字、重新生成" --> S5
    Q5 -- "否" --> S6["階段 6：角色參考圖<br/>對照風格聖經"]
    S6 --> Q6{"符合畫風？"}
    Q6 -- "否：重新生成" --> S6
    Q6 -- "是" --> S7["階段 7：生成影片片段<br/>Google Flow Veo Lite 720p，8 秒、16:9<br/>每支做縮圖總覽檢查，記錄主體位置 subject"]
    S7 --> Q7{"片段合格？"}
    Q7 -- "整段不合格：重生，最多 2 次" --> S7
    Q7 -- "只有部分有問題：剪掉壞段、定格慢推" --> S8
    Q7 -- "合格" --> S8["階段 8：縮圖<br/>問句標題＋2–4 詞縮圖文字，文字放在空白處"]
    S8 --> S9["階段 9：底片剪輯<br/>片段配合旁白長度、移除原音、加旁白<br/>音量正規化、淡出，不燒字卡"]
    S9 --> S9B["階段 9b：字幕與關鍵字動畫<br/>HTML/GSAP → Playwright 逐格渲染 → ffmpeg 疊加"]
    S9B --> Q9{"逐一抽格檢查：<br/>有遮到臉、身體、關鍵物件<br/>或文字斷行？"}
    Q9 -- "有：移位或縮小，只重渲染受影響段落" --> S9B
    Q9 -- "沒有" --> S10["階段 10：發布資訊包<br/>publish.md"]
    S10 --> END(["交付 MP4、縮圖與摘要<br/>請使用者看一遍確認同步與音量"])
```

> 流程中只有遇到真正的阻礙（未登入、點數用完、工具連不上）才會停下來，並回報卡在哪裡、已完成什麼。

### 各階段與使用工具

| 階段 | 工作 | 工具 | 主要產出 |
|---|---|---|---|
| 1 | 主題與查證 | 網路搜尋、原始論文或書籍、使用者講義 | `plan/topic.md`、`plan/facts.md` |
| 2 | 腳本 | Claude | 字幕版 `plan/voiceover.txt`、口說版 `plan/narr_spoken.json` |
| 3 | 角色設定 | Claude | `plan/characters.json` |
| 4 | 影片提示詞 | Claude | `plan/clips.json` |
| 5 | 旁白與對齊 | Google AI Studio、faster-whisper、ffmpeg | `audio/`、`plan/timing.json` |
| 6 | 角色參考圖 | Google Flow（Nano Banana） | `characters/` |
| 7 | 影片片段 | Google Flow（Veo Lite 720p） | `clips/` |
| 8 | 縮圖 | 影片畫格或生成圖＋Noto Sans CJK TC Black | `thumbnail/` |
| 9 | 底片剪輯 | ffmpeg | 尚未加字幕的底片 |
| 9b | 字幕與關鍵字動畫 | HTML/GSAP、Playwright、ffmpeg | `plan/kw.json`、`final/` |
| 10 | 發布資訊包 | Claude | `plan/publish.md` |

### 核心規則

- **不編造事實**：每個數字、人名、日期、引言都要對照真實來源並記入 `facts.md`；查不到就刪掉。
- **疊圖不遮主角**：字幕、貼紙、關鍵字動畫、縮圖文字都不能蓋住主角的臉、身體或該鏡頭的關鍵物件。
- **靜態畫面、只動鏡頭**：角色不做動畫，每個分鏡只有一個緩慢的鏡頭運動。
- **標題與縮圖一律用問句**。
- **先重用再生成**：舊影片裡合適的片段直接沿用，節省點數。
- **進度存在檔案裡**：全部放在 `why-studio/<slug>/`，中斷後可接續。

關鍵字動畫樣式有 7 種：`tag`、`source`（作者＋年份）、`versus`（A vs B）、`count`（數字跳動）、`stamp`、`chips`（三項清單）、`title`（大字概念詞）。

### 安裝與使用

以 Claude Code 為例，將整個資料夾放到個人技能目錄：

```bash
git clone https://github.com/greengarden0925/why-studio-video-tw ~/.claude/skills/why-studio-video-tw
```

接著輸入指令並附上主題：

```
/why-studio-video-tw 你的主題
```

事前準備：

- `SKILL.md` 指定從已安裝的 `ai2cash-why-studio` 外掛讀取參考文件與工具；本 repo 的 `references/`、`tools/`、`original-skills/` 附有相關檔案供查閱。
- 瀏覽器中已登入 Google Flow 與 Google AI Studio（生成影片會使用你的點數）。
- `ffmpeg`、`python3`、`faster-whisper`、`numpy`、Playwright。

### 已知限制

- `tools/align.py` 目前只擷取英文字母與數字（預設模型 `small.en`），**無法直接對齊中文旁白**。中文影片需依 `SKILL.md` 階段 5 的做法：用 faster-whisper 取得逐字時間，再以 `difflib` 只比對中日韓文字，並將鏡頭起點貼齊靜音段結尾。
- 本 repo 沒有附階段 9b 的疊圖渲染程式，需依 `SKILL.md` 的說明製作。
- `references/` 內部分規則是針對英文版（例如每鏡頭約 20 個英文字、旁白語氣）；中文影片以 `SKILL.md` 的設定為準。

### 檔案結構

```
SKILL.md                    # 主要技能指令（台灣華語版）
references/
  style-bible.md            # 角色與畫風規則
  script-formula.md         # 選題規則與 13 段式腳本結構
  video-prompts.md          # 多分鏡影片提示詞格式
  thumbnail-and-title.md    # 問句標題與縮圖規則
  generators.md             # 影片、圖片、語音生成工具說明
  branding.md               # YouTube 頻道品牌指南
tools/
  align.py                  # 旁白與腳本對齊（僅英文）
  assemble.py               # 影片組裝
original-skills/            # 原版 make-video、plan-video 技能（供參考）
```

### 致謝

改編自 Divine Okwong 的 AI2Cash Why Studio 外掛。

---

## English

A Claude skill for making ~3-minute, 16:9, 1080p AI stick-figure explainer videos with **Taiwan Mandarin** narration, word-by-word subtitles and keyword animations.

### Overview

This is the **Taiwan Mandarin edition** of `ai2cash-why-studio:make-video`. It delivers a finished MP4 with:

- Taiwan Mandarin voiceover (Google AI Studio TTS, voice: Sulafat)
- Word-by-word highlighted subtitles (Noto Sans CJK TC)
- Keyword animations (tag, source, versus, count, stamp, chips, title)
- Thumbnail and YouTube publish pack
- Overlay placement rules that never cover the main character

### Tools Used

- **Google Flow** (Veo Lite 720p) for video clip generation
- **Google AI Studio** for TTS speech generation
- **faster-whisper** for word-level alignment
- **Playwright** + HTML/GSAP for overlay rendering
- **ffmpeg** for compositing and final output

### File Structure

```
SKILL.md                          # Main skill instructions (Taiwan Mandarin edition)
references/
  style-bible.md                  # Character design rules (flat 2D stick figures)
  script-formula.md               # 13-section, 23-clip script structure
  video-prompts.md                # Multi-shot video prompt format
  thumbnail-and-title.md          # Question-style title and thumbnail rules
  generators.md                   # Video/image generation tool instructions
  branding.md                     # YouTube channel branding guide
tools/
  align.py                        # Voiceover-to-script alignment tool
  assemble.py                     # Video assembly pipeline
original-skills/
  make-video-SKILL.md             # Original make-video skill (for reference)
  plan-video-SKILL.md             # Original plan-video skill (for reference)
```

### Usage

Install as a Claude skill, then invoke with a topic:

```
/why-studio-video-tw
```

The skill runs straight through 10 stages: topic & facts, script, cast, video prompts, voiceover & alignment, character references, clips, thumbnail, base cut + overlays, and publish pack.

### Credits

Based on the [AI2Cash Why Studio](https://github.com/AI2Cash) plugin by Divine Okwong.
