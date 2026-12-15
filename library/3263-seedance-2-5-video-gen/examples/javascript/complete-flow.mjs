const apiKey = process.env.EVOLINK_API_KEY;
if (!apiKey) throw new Error("Set EVOLINK_API_KEY first");

const base = process.env.EVOLINK_API_BASE || "https://api.evolink.ai";
const model = process.env.SEEDANCE_MODEL || "seedance-2.5-text-to-video";
const prompt = process.env.SEEDANCE_PROMPT || "A paper airplane crosses a sunlit studio and lands on a desk; smooth tracking pan";
const imageUrls = (process.env.SEEDANCE_IMAGE_URLS || "").split(",").filter(Boolean);
const videoUrls = (process.env.SEEDANCE_VIDEO_URLS || "").split(",").filter(Boolean);
const audioUrls = (process.env.SEEDANCE_AUDIO_URLS || "").split(",").filter(Boolean);
const timeoutMs = Number(process.env.SEEDANCE_TIMEOUT_MS || 600000);

const models = new Set([
  "seedance-2.5-text-to-video",
  "seedance-2.5-image-to-video",
  "seedance-2.5-reference-to-video",
]);
if (!models.has(model)) throw new Error(`Unsupported SEEDANCE_MODEL: ${model}`);
if (model.endsWith("image-to-video") && (imageUrls.length < 1 || imageUrls.length > 2)) {
  throw new Error("Image-to-video requires one or two SEEDANCE_IMAGE_URLS");
}
if (model.endsWith("reference-to-video") && imageUrls.length + videoUrls.length + audioUrls.length === 0) {
  throw new Error("Reference-to-video requires at least one media URL");
}

const headers = {
  Authorization: `Bearer ${apiKey}`,
  "Content-Type": "application/json",
  "X-EvoLink-Source": "skill",
  "X-EvoLink-Skill": "seedance-2-5-video-gen",
  "X-EvoLink-Package": "evolink-seedance-2-5",
  "X-EvoLink-Campaign": "seedance-2-5-video-gen",
  "X-EvoLink-Touchpoint": "first_call",
};

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const text = await response.text();
  let data;
  try { data = text ? JSON.parse(text) : {}; } catch { data = { raw: text }; }
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}: ${JSON.stringify(data)}`);
  return data;
}

const payload = {
  model,
  prompt,
  duration: 5,
  quality: "720p",
  aspect_ratio: "adaptive",
  output_format: "mp4",
  generate_audio: true,
  content_filter: true,
  ...(imageUrls.length ? { image_urls: imageUrls } : {}),
  ...(videoUrls.length ? { video_urls: videoUrls } : {}),
  ...(audioUrls.length ? { audio_urls: audioUrls } : {}),
};

const task = await requestJson(`${base}/v1/videos/generations`, {
  method: "POST",
  headers,
  body: JSON.stringify(payload),
});
if (!task.id) throw new Error(`Create response did not return id: ${JSON.stringify(task)}`);
console.log(`TASK_SUBMITTED: task_id=${task.id}`);

const deadline = Date.now() + timeoutMs;
while (Date.now() < deadline) {
  const current = await requestJson(`${base}/v1/tasks/${task.id}`, {
    headers: { Authorization: `Bearer ${apiKey}` },
  });
  if (current.status === "completed") {
    console.log(JSON.stringify(current, null, 2));
    for (const url of current.results || []) console.log(`RESULT_URL=${url}`);
    process.exit(0);
  }
  if (current.status === "failed") throw new Error(`Task failed: ${JSON.stringify(current)}`);
  await new Promise((resolve) => setTimeout(resolve, 5000));
}
throw new Error(`Timed out waiting for task ${task.id}; query the same task later instead of resubmitting`);
