---
name: youtube-subtitle-generator
description: 將影片檔自動轉錄為 SRT 字幕檔（繁體中文，技術名詞保留英文），適合 YouTube 上傳。當使用者想把 mp4/avi/mov/mkv 等影片轉成字幕、提到「字幕」「SRT」「影片轉文字」「whisper」「語音辨識」「transcribe」，或想從影片擷取講話內容轉為文字檔時，務必使用此 skill。
---

# YouTube 字幕產生器

使用 faster-whisper 將影片語音轉錄為 SRT 字幕檔，輸出繁體中文（技術名詞保留英文）。預設針對程式設計教學影片調校，但可換主題使用。

腳本位於 `scripts/generate_subtitles.py`，流程是：掃描資料夾內所有影片 → 用 faster-whisper 辨識 → 透過 `initial_prompt` 引導保留英文術語 → OpenCC 強制轉繁體 → 在 `subtitles/` 輸出 `.srt`。

---

## ⚠️ 重要：沙盒環境限制（Cowork / 雲端 VM）

faster-whisper 需要從 HuggingFace 下載模型（small ~244MB, medium ~769MB, large-v3 ~1.5GB）。**沙盒環境（如 Cowork 的 Linux VM）通常無法對外連線至 HuggingFace**，會遇到以下錯誤：

- `httpcore.ProxyError: 403 Forbidden`（受 proxy 阻擋）
- `ImportError: ... 'socksio' package is not installed`（SOCKS proxy 支援缺失）
- 連線逾時（`curl` 回傳 `000`）

即使安裝 `httpx[socks]` 也無法解決，因為沙盒根本無法連到 HuggingFace 或其他模型下載站。

**正確做法：將腳本存到使用者的本機資料夾（如 ~/Downloads），請使用者在自己的 Mac/PC 終端機中執行。** 不要嘗試在沙盒內執行轉錄——一定會失敗。

---

## 工作流程

### 1. 確認使用者環境

先詢問使用者的硬體環境，因為參數需要對應調整：

| 環境 | device | compute_type | 額外參數 |
|---|---|---|---|
| **Mac Apple Silicon (M1/M2/M3/M4)** | `cpu` | `int8` | `cpu_threads=8`（M1）、`10`（M1 Pro）、`12`（M1 Max/M2+） |
| **Mac Intel** | `cpu` | `int8` | `cpu_threads=4`（依核心數調整） |
| **Windows/Linux + NVIDIA GPU** | `cuda` | `float16` | 不需額外設定 |
| **Windows/Linux 僅 CPU** | `cpu` | `int8` | `cpu_threads` 依核心數調整 |

### 2. 產生腳本並存到使用者資料夾

從本 skill 的 `scripts/generate_subtitles.py` 讀取腳本範本，根據使用者環境調整以下設定後，存到使用者的影片所在資料夾：

- `MODEL_NAME`：依精準度需求選擇（使用者要「最精準」→ `large-v3`；要「快」→ `small` 或 `medium`）
- `SPECIFIC_FILES`：填入使用者指定的影片檔名
- `initial_prompt`：依影片主題調整（見「客製化提示詞」章節）
- `WhisperModel(...)` 的 `device`、`compute_type`、`cpu_threads`：依上表調整

### 3. 告知使用者在本機執行

請使用者在終端機依序執行：

```bash
pip install faster-whisper opencc-python-reimplemented
cd ~/Downloads   # 或影片所在資料夾
python3 generate_subtitles.py
```

首次執行會自動下載模型。字幕輸出於 `./subtitles/` 目錄。

若遇到 `httpx[socks]` 相關錯誤，額外安裝：
```bash
pip install "httpx[socks]"
```

---

## 模型選擇

| 模型 | 大小 | 品質 | M1 Mac 預估時間（每小時音訊） |
|---|---|---|---|
| `tiny` | ~39MB | 最低 | ~2 分鐘 |
| `base` | ~74MB | 低 | ~4 分鐘 |
| `small` | ~244MB | 中等 | ~10 分鐘 |
| `medium` | ~769MB | 好 | ~25 分鐘 |
| `large-v3` | ~1.5GB | 最佳 | ~50 分鐘 |

---

## Apple Silicon (M1/M2/M3/M4) 最佳化

Mac Apple Silicon 不支援 CUDA，必須走 CPU 路徑，但原生 int8 效能極佳。最佳參數組合：

```python
model = WhisperModel(
    "large-v3",
    device="cpu",           # M1/M2/M3 不支援 CUDA，不要用 "cuda" 會報錯
    compute_type="int8",    # CPU 上最快選項，Apple Silicon int8 效能極佳
    cpu_threads=8,          # M1: 8, M1 Pro: 10, M1 Max/M2+: 12
    num_workers=1,          # 平行解碼加速
)
```

轉錄參數（追求最高精準度）：

```python
segments, info = model.transcribe(
    str(video_path),
    language="zh",
    task="transcribe",
    initial_prompt=PROMPT,
    beam_size=5,                      # 搜尋寬度：5=平衡，1=最快
    best_of=5,                        # 取最佳結果
    temperature=0.0,                  # 貪婪解碼：確定性最高
    vad_filter=True,                  # 過濾靜音段，減少幻覺
    vad_parameters={"min_silence_duration_ms": 800},  # 靜音至少 800ms 才切段，避免過度切割
    condition_on_previous_text=False,  # 不使用前一段文字作為提示，避免錯誤累積
)
```

---

## 客製化提示詞

`initial_prompt` 是影響辨識品質最大的設定——比換模型大小更有效。請根據影片主題列出 5–15 個常見英文術語。

### Java 課程（預設）

```
以下是Java程式設計課程的繁體中文講解。技術名詞請保留英文，例如：
Java, Class, Object, Method, Interface, Array, String, int, boolean,
Constructor, Inheritance, Polymorphism, ArrayList, HashMap, Exception,
static, void, public, private, extends, implements, abstract, package,
import, for, while, if, else, return, new, this, super, null, try, catch,
finally, throws, override, interface, enum, generics, lambda, stream。
```

### Python 課程

```
以下是Python程式設計課程的繁體中文講解。技術名詞請保留英文，例如：
Python, list, dict, tuple, set, function, class, import, pip, virtualenv,
DataFrame, NumPy, Pandas, matplotlib, lambda, decorator, generator。
```

### 機器學習

```
以下是機器學習課程的繁體中文講解。技術名詞請保留英文，例如：
Machine Learning, Deep Learning, Neural Network, CNN, RNN, Transformer,
GPU, epoch, batch size, learning rate, loss function, overfitting, dropout。
```

若影片是其他主題，**主動建議使用者修改提示詞**，列出該領域常見的英文術語。

---

## 其他可調設定

腳本頂部設定區：

- `MODEL_NAME`：模型名稱，見上方模型選擇表
- `MODEL_PATH`：若已手動下載模型，填入路徑可跳過下載
- `OUTPUT_DIR`：字幕輸出位置，預設 `./subtitles/`
- `SPECIFIC_FILES`：指定要處理的影片檔名清單，留空則處理資料夾內所有影片
- `CPU_THREADS`：CPU 執行緒數，依處理器核心數調整
- `NUM_WORKERS`：平行 decode worker 數，建議 1
- `BEAM_SIZE`：搜尋寬度，5=平衡，1=最快，10=最精準但慢

---

## 注意事項

- 輸出為單一繁體中文 SRT 檔，**不是雙語**。若需要英文字幕，要另外用 `task="translate"` 跑一次。
- Mac Apple Silicon 使用者：不要嘗試 `device="cuda"`，會直接報錯。請用 `device="cpu"` + `compute_type="int8"`。
- 若 `pip install` 遇到權限問題，Mac 使用者可加 `--user` 或使用 `python3 -m pip install`。
- 354MB 影片用 M1 + large-v3 大約 20–40 分鐘，請使用者耐心等候。
- OpenCC 使用 `s2twp`（簡體→繁體台灣標準）做最終轉換，確保輸出為正體中文。
