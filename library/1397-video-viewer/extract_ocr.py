import os
import json
import easyocr

OUTPUT_DIR = "outputs"
FRAME_DIR = os.path.join(OUTPUT_DIR, "keyframes")

keyframes_json = os.path.join(OUTPUT_DIR, "keyframes.json")
ocr_output = os.path.join(OUTPUT_DIR, "ocr.json")

reader = easyocr.Reader(['en'])

with open(keyframes_json, "r", encoding="utf-8") as f:
    keyframes = json.load(f)

results = []

for frame_data in keyframes:
    image_path = frame_data["frame_path"]
    timestamp = frame_data["timestamp"]

    print(f"[OCR] {image_path}")

    detected = reader.readtext(image_path)

    extracted_text = []

    for item in detected:
        text = item[1]
        confidence = item[2]

        if confidence > 0.4:
            extracted_text.append(text)

    results.append({
        "timestamp": timestamp,
        "frame_path": image_path,
        "text": extracted_text
    })

with open(ocr_output, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"[DONE] OCR results saved to {ocr_output}")