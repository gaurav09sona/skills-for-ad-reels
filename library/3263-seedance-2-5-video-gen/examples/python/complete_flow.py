import os
import time
import requests

api_key = os.environ.get("EVOLINK_API_KEY")
if not api_key:
    raise SystemExit("Set EVOLINK_API_KEY first")

base = os.environ.get("EVOLINK_API_BASE", "https://api.evolink.ai")
model = os.environ.get("SEEDANCE_MODEL", "seedance-2.5-text-to-video")
prompt = os.environ.get(
    "SEEDANCE_PROMPT",
    "A paper airplane crosses a sunlit studio and lands on a desk; smooth tracking pan",
)
image_urls = [url for url in os.environ.get("SEEDANCE_IMAGE_URLS", "").split(",") if url]
video_urls = [url for url in os.environ.get("SEEDANCE_VIDEO_URLS", "").split(",") if url]
audio_urls = [url for url in os.environ.get("SEEDANCE_AUDIO_URLS", "").split(",") if url]
timeout_seconds = int(os.environ.get("SEEDANCE_TIMEOUT_SECONDS", "600"))

models = {
    "seedance-2.5-text-to-video",
    "seedance-2.5-image-to-video",
    "seedance-2.5-reference-to-video",
}
if model not in models:
    raise SystemExit(f"Unsupported SEEDANCE_MODEL: {model}")
if model.endswith("image-to-video") and not 1 <= len(image_urls) <= 2:
    raise SystemExit("Image-to-video requires one or two SEEDANCE_IMAGE_URLS")
if model.endswith("reference-to-video") and not image_urls + video_urls + audio_urls:
    raise SystemExit("Reference-to-video requires at least one media URL")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "X-EvoLink-Source": "skill",
    "X-EvoLink-Skill": "seedance-2-5-video-gen",
    "X-EvoLink-Package": "evolink-seedance-2-5",
    "X-EvoLink-Campaign": "seedance-2-5-video-gen",
    "X-EvoLink-Touchpoint": "first_call",
}

payload = {
    "model": model,
    "prompt": prompt,
    "duration": 5,
    "quality": "720p",
    "aspect_ratio": "adaptive",
    "output_format": "mp4",
    "generate_audio": True,
    "content_filter": True,
}
if image_urls:
    payload["image_urls"] = image_urls
if video_urls:
    payload["video_urls"] = video_urls
if audio_urls:
    payload["audio_urls"] = audio_urls

create_response = requests.post(
    f"{base}/v1/videos/generations", headers=headers, json=payload, timeout=60
)
if not create_response.ok:
    raise SystemExit(f"Create failed: {create_response.status_code} {create_response.text}")
task = create_response.json()
task_id = task.get("id")
if not task_id:
    raise SystemExit(f"Create response did not return id: {task}")
print(f"TASK_SUBMITTED: task_id={task_id}")

deadline = time.time() + timeout_seconds
while time.time() < deadline:
    poll_response = requests.get(
        f"{base}/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=30,
    )
    if not poll_response.ok:
        raise SystemExit(f"Poll failed: {poll_response.status_code} {poll_response.text}")
    current = poll_response.json()
    if current.get("status") == "completed":
        print(current)
        for url in current.get("results", []):
            print(f"RESULT_URL={url}")
        raise SystemExit(0)
    if current.get("status") == "failed":
        raise SystemExit(f"Task failed: {current}")
    time.sleep(5)

raise SystemExit(
    f"Timed out waiting for task {task_id}; query the same task later instead of resubmitting"
)
