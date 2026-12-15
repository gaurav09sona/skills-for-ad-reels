#!/usr/bin/env node

const API_BASE = process.env.EVOLINK_API_BASE || "https://api.evolink.ai";
const API_KEY = process.env.EVOLINK_API_KEY;
const TIMEOUT_MS = 900_000;

if (!API_KEY) {
  throw new Error("EVOLINK_API_KEY is not set");
}

async function requestJson(method, path, body) {
  const headers = { Authorization: `Bearer ${API_KEY}` };
  if (body) {
    Object.assign(headers, {
      "Content-Type": "application/json",
      "X-EvoLink-Source": "skill",
      "X-EvoLink-Skill": "minimax-h3-video-gen",
      "X-EvoLink-Package": "evolink-minimax-h3-skill",
      "X-EvoLink-Campaign": "minimax-h3-video-gen",
      "X-EvoLink-Touchpoint": "first_run",
    });
  }
  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await response.text();
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error(`HTTP ${response.status}: ${text}`);
  }
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${JSON.stringify(data)}`);
  }
  return data;
}

const MODEL = "minimax-h3-text-to-video";
const models = (await requestJson("GET", "/v1/models")).data ?? [];
if (!models.some((item) => item.id === MODEL)) {
  throw new Error(
    `Model ${MODEL} is not listed by GET /v1/models for this key; no generation task was submitted`,
  );
}
console.log(`MODEL_AVAILABLE=true model=${MODEL}`);

const created = await requestJson("POST", "/v1/videos/generations", {
  model: MODEL,
  prompt: "A cinematic macro shot of a green glass frog breathing on a rain-covered leaf",
  duration: 5,
  quality: "2k",
  aspect_ratio: "16:9",
});

if (!created.id) throw new Error(`Create response did not contain id: ${JSON.stringify(created)}`);
console.log(`TASK_SUBMITTED: task_id=${created.id}`);

const deadline = Date.now() + TIMEOUT_MS;
while (Date.now() < deadline) {
  const task = await requestJson("GET", `/v1/tasks/${created.id}`);
  if (task.status === "completed") {
    if (!Array.isArray(task.results) || task.results.length === 0) {
      throw new Error(`Task completed without results: ${JSON.stringify(task)}`);
    }
    for (const result of task.results) console.log(`RESULT_URL=${result}`);
    process.exit(0);
  }
  if (task.status === "failed") throw new Error(`Task failed: ${JSON.stringify(task.error)}`);
  if (!["pending", "processing"].includes(task.status)) {
    throw new Error(`Unexpected task status: ${task.status}`);
  }
  console.log(`STATUS_UPDATE: status=${task.status} progress=${task.progress ?? 0}`);
  await new Promise((resolve) => setTimeout(resolve, 10_000));
}

throw new Error(`POLL_TIMEOUT: task_id=${created.id}`);
