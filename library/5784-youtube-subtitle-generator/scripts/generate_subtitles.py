#!/usr/bin/env python3
"""
YouTube 字幕產生器
使用 faster-whisper 將影片語音轉錄為繁體中文 SRT 字幕檔
技術名詞保留英文

⚠️ 此腳本需在使用者本機執行，不可在沙盒/雲端 VM 中執行（無法下載模型）。

針對 Apple Silicon (M1/M2/M3/M4) 最佳化：
  - device：cpu（Apple Silicon 不支援 CUDA）
  - compute_type：int8（CPU 最快選項，Apple Silicon int8 效能極佳）
  - cpu_threads：8（M1）/ 10（M1 Pro）/ 12（M1 Max/M2+）
  - num_workers：1（平行解碼加速）

使用方式：
  1. 安裝依賴：pip install faster-whisper opencc-python-reimplemented tqdm
  2. 調整下方設定區的參數
  3. 執行：python3 generate_subtitles.py
  4. 字幕輸出於同資料夾的 subtitles/ 目錄

模型選項（由快到慢、品質由低到高）：
  tiny   ~39MB   | base  ~74MB   | small ~244MB
  medium ~769MB  | large-v3 ~1.5GB（最佳品質）
"""

import sys
from pathlib import Path

# ─── 設定區 ─────────────────────────────────────────────────────────────────
# 模型名稱（建議：追求精準用 large-v3，追求速度用 small 或 medium）
MODEL_NAME = "large-v3"

# 若已手動下載模型，填入資料夾路徑；否則留空自動從 HuggingFace 下載
MODEL_PATH = ""

# 影片來源資料夾（預設：腳本所在資料夾）
VIDEO_DIR = Path(__file__).parent

# 字幕輸出資料夾
OUTPUT_DIR = Path(__file__).parent / "subtitles"

# 只處理指定的影片檔（留空則處理資料夾內所有影片）
# 範例：SPECIFIC_FILES = ["lecture01.mp4", "lecture02.mp4"]
SPECIFIC_FILES = []


# ─── 硬體參數 ───────────────────────────────────────────────────────────────
# Apple Silicon M1:     device="cpu", compute_type="int8", CPU_THREADS=8
# Apple Silicon M1 Pro: device="cpu", compute_type="int8", CPU_THREADS=10
# Apple Silicon M1 Max+: device="cpu", compute_type="int8", CPU_THREADS=12
# NVIDIA GPU:           device="cuda", compute_type="float16"
# Intel/AMD CPU:        device="cpu", compute_type="int8", CPU_THREADS=依實體核心數

# 自動偵測 CPU 執行緒數 (自動取得最高 thread 數), 若偵測失敗預設為 8
import os
CPU_THREADS = os.cpu_count() or 8

#控制   batching  並行數 目前python 使用單檔 所以即時轉錄 = 1 
NUM_WORKERS  = 1      

# 自動偵測運算裝置
try:
    import torch
    if torch.cuda.is_available():
        DEVICE = "cuda"
        COMPUTE_TYPE = "float16" # NVIDIA GPU 建議用 float16 加速
        DEVICE_NAME = "NVIDIA GPU (CUDA)"
    elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        # ⚠️ faster-whisper (CTranslate2) 不支援 Mac MPSGPU，必須使用 CPU 搭配 int8 最佳化
        DEVICE = "cpu"
        COMPUTE_TYPE = "int8"
        DEVICE_NAME = "Apple Silicon CPU"
    else:
        DEVICE = "cpu"
        COMPUTE_TYPE = "int8"
        DEVICE_NAME = "CPU"
except ImportError:
    # 預防未安裝 PyTorch 的情況
    DEVICE = "cpu"
    COMPUTE_TYPE = "int8"
    DEVICE_NAME = "CPU"


# ─── 轉錄參數 ───────────────────────────────────────────────────────────────
BEAM_SIZE    = 5     # 搜尋寬度：5=平衡，1=最快，10=最精準但慢
BEST_OF      = 5     # 取最佳結果
TEMPERATURE  = 0.0   # 貪婪解碼：0=確定性最高
# ─────────────────────────────────────────────────────────────────────────────

VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".m4v"}

# ─── 提示詞（依影片主題修改，這是影響辨識品質最大的設定）──────────────────
# 預設：Java 程式設計課程
INITIAL_PROMPT = (
    "以下是Java程式設計課程的繁體中文講解。技術名詞請保留英文，例如："
    "Java, Class, Object, Method, Interface, Array, String, int, boolean, "
    "Constructor, Inheritance, Polymorphism, ArrayList, HashMap, Exception, "
    "static, void, public, private, extends, implements, abstract, package, "
    "import, for, while, if, else, return, new, this, super, null, try, catch, "
    "finally, throws, override, interface, enum, generics, lambda, stream。"
)

# Python 課程範例（取消註解即可使用）：
# INITIAL_PROMPT = (
#     "以下是Python程式設計課程的繁體中文講解。技術名詞請保留英文，例如："
#     "Python, list, dict, tuple, set, function, class, import, pip, virtualenv, "
#     "DataFrame, NumPy, Pandas, matplotlib, lambda, decorator, generator。"
# )

# 機器學習範例：
# INITIAL_PROMPT = (
#     "以下是機器學習課程的繁體中文講解。技術名詞請保留英文，例如："
#     "Machine Learning, Deep Learning, Neural Network, CNN, RNN, Transformer, "
#     "GPU, epoch, batch size, learning rate, loss function, overfitting, dropout。"
# )
# ─────────────────────────────────────────────────────────────────────────────


def format_timestamp(seconds: float) -> str:
    """將秒數轉為 SRT 時間格式 HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def segments_to_srt(segments) -> str:
    """將 whisper segments 轉為 SRT 格式字串"""
    lines = []
    for i, seg in enumerate(segments, start=1):
        start = format_timestamp(seg.start)
        end = format_timestamp(seg.end)
        text = seg.text.strip()
        if text:
            lines.append(f"{i}\n{start} --> {end}\n{text}\n")
    return "\n".join(lines)


def process_video(video_path: Path, model, cc) -> None:
    """處理單一影片，輸出 SRT 字幕"""
    print(f"\n▶  處理：{video_path.name}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / (video_path.stem + ".srt")

    if out_path.exists():
        print(f"   ⏭  已存在，跳過：{out_path.name}")
        return

    print("   🔊 語音辨識中（請耐心等候）…")
    segments, info = model.transcribe(
        str(video_path),
        language="zh",
        task="transcribe",
        initial_prompt=INITIAL_PROMPT,
        beam_size=BEAM_SIZE,
        best_of=BEST_OF,
        temperature=TEMPERATURE,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 800},  # 靜音至少 800ms 才切段，避免過度切割
        condition_on_previous_text=False,  # 不使用前一段文字作為提示，避免錯誤累積
    )

    detected_lang = getattr(info, "language", "unknown")
    lang_prob = getattr(info, "language_probability", 0)
    print(f"   📝 偵測語言：{detected_lang}（信心度 {lang_prob:.1%}）")

    class Seg:
        def __init__(self, start, end, text):
            self.start = start
            self.end = end
            self.text = text

    all_segments = []
    duration = getattr(info, "duration", 0.0)

    from tqdm import tqdm
    with tqdm(total=round(duration, 2), unit="s", desc="   進度", bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}s [{elapsed}<{remaining}]") as pbar:
        last_end = 0.0
        for seg in segments:
            converted = cc.convert(seg.text)
            all_segments.append(Seg(seg.start, seg.end, converted))
            
            # 即時顯示辨識出的文字
            time_str = f"[{format_timestamp(seg.start)} -> {format_timestamp(seg.end)}]"
            tqdm.write(f"   💬 {time_str} {converted}")
            
            # 更新進度條
            advance = max(0.0, seg.end - last_end)
            pbar.update(round(advance, 2))
            last_end = seg.end
            
        # 確保最後進度條有填滿
        remaining = duration - last_end
        if remaining > 0:
            pbar.update(round(remaining, 2))

    srt_content = segments_to_srt(all_segments)
    out_path.write_text(srt_content, encoding="utf-8")
    print(f"   ✅ 完成：{out_path}")


def main():
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("❌ 找不到 faster-whisper，請執行：pip install faster-whisper")
        sys.exit(1)

    try:
        import opencc
        cc = opencc.OpenCC("s2twp")  # 簡體→繁體（台灣標準）
    except ImportError:
        print("❌ 找不到 opencc，請執行：pip install opencc-python-reimplemented")
        sys.exit(1)

    try:
        from tqdm import tqdm
    except ImportError:
        print("❌ 找不到 tqdm，請執行：pip install tqdm")
        sys.exit(1)

    model_path = MODEL_PATH if MODEL_PATH else MODEL_NAME
    print(f"📦 載入模型：{model_path}（首次執行需從網路下載）")
    print(f"   偵測硬體：{DEVICE_NAME}")
    print(f"   device={DEVICE}  compute_type={COMPUTE_TYPE}  "
          f"threads={CPU_THREADS}  workers={NUM_WORKERS}")

    model = WhisperModel(
        model_path,
        device=DEVICE,
        compute_type=COMPUTE_TYPE,
        cpu_threads=CPU_THREADS,
        num_workers=NUM_WORKERS,
    )
    print("✅ 模型就緒")

    video_dir = Path(VIDEO_DIR)
    if SPECIFIC_FILES:
        videos = [video_dir / f for f in SPECIFIC_FILES if (video_dir / f).exists()]
        missing = [f for f in SPECIFIC_FILES if not (video_dir / f).exists()]
        if missing:
            print(f"⚠️  找不到檔案：{missing}")
    else:
        videos = sorted(
            p for p in video_dir.iterdir()
            if p.suffix.lower() in VIDEO_EXTENSIONS
        )

    if not videos:
        print("❌ 找不到任何影片檔")
        sys.exit(1)

    print(f"\n🎬 共 {len(videos)} 個影片")
    for v in videos:
        process_video(v, model, cc)

    print(f"\n🎉 全部完成！字幕儲存於：{OUTPUT_DIR}")


if __name__ == "__main__":
    main()
