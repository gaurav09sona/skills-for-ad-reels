import os
import json
from PIL import Image
from transformers import AutoModelForCausalLM, AutoTokenizer

OUTPUT_DIR = "outputs"
FRAME_DIR = os.path.join(OUTPUT_DIR, "keyframes")

keyframes_json = os.path.join(OUTPUT_DIR, "keyframes.json")
analysis_output = os.path.join(OUTPUT_DIR, "frame_analysis.json")

print("[INFO] Loading Moondream model...")

model_id = "vikhyatk/moondream2"

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True
)

with open(keyframes_json, "r", encoding="utf-8") as f:
    keyframes = json.load(f)

results = []

for frame_data in keyframes:
    image_path = frame_data["frame_path"]
    timestamp = frame_data["timestamp"]

    print(f"[ANALYZE] {image_path}")

    image = Image.open(image_path)

    description = model.answer_question(
        image,
        "Describe this frame in detail.",
        tokenizer
    )

    results.append({
        "timestamp": timestamp,
        "frame_path": image_path,
        "description": description
    })

with open(analysis_output, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"[DONE] Frame analysis saved to {analysis_output}")