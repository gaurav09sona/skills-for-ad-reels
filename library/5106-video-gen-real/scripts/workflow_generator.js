#!/usr/bin/env node
/**
 * ComfyUI 工作流生成器
 * 支持 T2V 和 I2V 模式
 * 长镜头自动拆分：超过 6.83 秒自动拆成多段
 */

const fs = require('fs');
const path = require('path');

const CONFIG = {
  width: 480,
  height: 832,
  fps: 24,
  steps: 27,
  cfg: 5,
  shift: 5,
  model: "Wan2_1-T2V-1_3B_fp8_e4m3fn.safetensors",
  i2v_model: "Wan-I2V-1_3B-KwaiVGI_CamCloneMaster_Step9500_bf16.safetensors",
  vae: "Wan2_1_VAE_bf16.safetensors",
  text_encoder: "umt5-xxl-enc-fp8_e4m3fn.safetensors",
  maxShotDuration: 6.83   // VHS 编码限制，最长 6.83 秒
};

// 将长镜头拆分成多个 6-7 秒的片段
// 用法: splitLongShot(name, duration, seed) → [{ name, duration, seed }]
function splitLongShot(name, duration, seed) {
  const maxDur = CONFIG.maxShotDuration || 6.83;
  if (duration <= maxDur) {
    return [{ name: name, duration: duration, seed: seed }];
  }

  const segments = [];
  const numSegments = Math.ceil(duration / maxDur);
  const segDuration = parseFloat((duration / numSegments).toFixed(2));

  for (let i = 0; i < numSegments; i++) {
    let dur = i < numSegments - 1 ? segDuration : parseFloat((duration - segDuration * (numSegments - 1)).toFixed(2));
    if (dur <= 0.1) dur = 0.1;

    segments.push({
      name: numSegments > 1 ? `${name}_seg${i + 1}` : name,
      duration: dur,
      seed: seed + i * 100
    });
  }

  return segments;
}

// 场景转换关键词
const TRANSITION_KEYWORDS = [
  '转场', '之后', '接着', '然后', '来到', '前往', '进入', '走出',
  '切换', '变化', '突然', '场景', '画面', '镜头', '转到',
  '全景', '外景', '引出', '对比', '闪回', '闪切',
  'cut to', 'transition', 'then', 'next', 'move to', 'enter'
];

// 场景类别关键词（用于判断不同场景）
const SCENE_CATEGORIES = {
  ancient: ['古代', '宫殿', '皇帝', '后宫', '妃子', '寺庙', '尼姑', '宫廷', '武则天', '李治', '皇后', '封后'],
  modern: ['职场', '同事', '公司', '电脑', '手机', '邮件', '会议', '工位', '年会', '团建', '老板', '群聊'],
  temple: ['感业寺', '佛前', '剃度', '尼姑'],
  palace: ['宫殿', '后宫', '回宫', '封后', '争宠']
};

function detectSceneCategory(text) {
  const lower = text.toLowerCase();
  for (const [cat, keywords] of Object.entries(SCENE_CATEGORIES)) {
    for (const kw of keywords) {
      if (lower.includes(kw)) return cat;
    }
  }
  return 'other';
}

// 判断是否场景转换
function isSceneTransition(prompt, prevPrompt, videoDesc, prevVideoDesc) {
  if (!prevPrompt) return false;

  const currentDesc = (videoDesc || prompt);
  const prevDesc = (prevVideoDesc || prevPrompt);
  const currentScene = detectSceneCategory(currentDesc);
  const prevScene = detectSceneCategory(prevDesc);
  if (currentScene !== prevScene && currentScene !== 'other' && prevScene !== 'other') {
    return true;
  }

  const combined = (prompt + ' ' + (videoDesc || '') + ' ' + prevPrompt + ' ' + (prevVideoDesc || '')).toLowerCase();
  for (const keyword of TRANSITION_KEYWORDS) {
    if (combined.includes(keyword.toLowerCase())) {
      return true;
    }
  }

  return false;
}

// 根据场景自动计算 strength
function calculateStrength(prompt, prevPrompt, isI2V, videoDesc, prevVideoDesc) {
  if (!isI2V) return 1.0;

  if (isSceneTransition(prompt, prevPrompt, videoDesc, prevVideoDesc)) {
    return 0.45;
  } else {
    return 0.65;
  }
}

function getNegativePrompt(sceneType) {
  const base = "nsfw, low quality, blurry, distorted face, extra limbs, bad anatomy, ugly, watermark, text, signature, logo, messy background, duplicate, mutilated, cropped, jpeg artifacts, flickering, temporal artifacts, shimmering, fish scale pattern, ghosting, motion artifacts, frame blending";
  const faces = "Caucasian, European face, white person, blonde hair, blue eyes, Western face, non-Asian face";
  const styleExcludes = {
    ancient_palace: "modern elements, Indian style, Southeast Asian style",
    ancient_temple: "modern elements, Indian style, Southeast Asian style",
    modern: "Indian style, Southeast Asian style",
    transition: "modern elements, Indian style, Southeast Asian style"
  };
  const style = styleExcludes[sceneType] || styleExcludes.ancient_palace;
  return `${base}, ${faces}, ${style}`;
}

function createWorkflow(options) {
  const {
    prompt,
    negative = null,
    seed,
    duration = 5,
    filename,
    startFrame = null,
    prevPrompt = null,
    videoDesc = null,
    prevVideoDesc = null,
    quality = 'high',
    sceneType = 'ancient_palace'
  } = options;

  const finalNegative = negative || getNegativePrompt(sceneType);
  const actualSeed = seed + Math.floor(Date.now() % 10000);
  const useI2V = startFrame !== null;
  const strength = calculateStrength(prompt, prevPrompt, useI2V, videoDesc, prevVideoDesc);

  const qualitySettings = {
    high:   { width: 480, height: 832, frames: Math.round(duration * 24), steps: 27 },
    medium: { width: 480, height: 832, frames: Math.round(duration * 18), steps: 20 },
    low:    { width: 320, height: 576, frames: Math.round(duration * 16), steps: 15 }
  };

  const settings = qualitySettings[quality] || qualitySettings.high;
  const { width, height, frames: numFrames, steps } = settings;

  const workflow = {
    "11": { class_type: "WanVideoTorchCompileSettings", inputs: { backend: "inductor", fullgraph: false, mode: "default", dynamic: false, dynamo_cache_size_limit: 64, compile_transformer_blocks_only: true }},
    "12": { class_type: "WanVideoModelLoader", inputs: { model: useI2V ? CONFIG.i2v_model : CONFIG.model, base_precision: "bf16", quantization: "disabled", load_device: "offload_device", attention_mode: "sageattn_compiled", compile_args: ["11", 0] }},
    "13": { class_type: "WanVideoBlockSwap", inputs: { blocks_to_swap: 20, offload_img_emb: false, offload_txt_emb: false, use_non_blocking: true, vace_blocks_to_swap: 0 }},
    "14": { class_type: "WanVideoSetBlockSwap", inputs: { model: ["12", 0], block_swap_args: ["13", 0] }},
    "16": { class_type: "WanVideoVAELoader", inputs: { model_name: CONFIG.vae, precision: "bf16" }},
    "18": { class_type: "WanVideoTextEncodeCached", inputs: { model_name: CONFIG.text_encoder, precision: "bf16", positive_prompt: prompt, negative_prompt: finalNegative, quantization: "disabled", use_disk_cache: true, device: "gpu" }}
  };

  if (useI2V) {
    workflow["17"] = { class_type: "LoadImage", inputs: { image: startFrame }};
    workflow["20"] = { class_type: "WanVideoImageToVideoEncode", inputs: {
      width: CONFIG.width, height: CONFIG.height, num_frames: numFrames,
      noise_aug_strength: 0.0,
      start_latent_strength: strength,
      end_latent_strength: 1.0,
      force_offload: true, vae: ["16", 0], start_image: ["17", 0]
    }};
  } else {
    workflow["23"] = { class_type: "WanVideoEmptyEmbeds", inputs: { width: CONFIG.width, height: CONFIG.height, num_frames: numFrames }};
  }

  workflow["24"] = { class_type: "WanVideoSchedulerv2", inputs: { scheduler: "unipc", steps: CONFIG.steps, shift: CONFIG.shift, start_step: 0, end_step: -1 }};
  workflow["19"] = { class_type: "WanVideoSamplerv2", inputs: { cfg: CONFIG.cfg, seed: actualSeed, force_offload: true, add_noise_to_samples: false, model: ["14", 0], image_embeds: useI2V ? ["20", 0] : ["23", 0], scheduler: ["24", 0], text_embeds: ["18", 0] }};
  workflow["25"] = { class_type: "WanVideoDecode", inputs: { enable_vae_tiling: true, tile_x: 720, tile_y: 720, tile_stride_x: 360, tile_stride_y: 360, normalization: "default", vae: ["16", 0], samples: ["19", 0] }};
  const safeName = path.basename(filename, path.extname(filename));
  workflow["27"] = { class_type: "VHS_VideoCombine", inputs: { frame_rate: CONFIG.fps, loop_count: 0, filename_prefix: safeName, format: "video/h264-mp4", pix_fmt: "yuv420p", crf: 19, save_metadata: true, trim_to_audio: false, pingpong: false, save_output: true, images: ["25", 0] }};

  return { prompt: workflow };
}

// 导出
module.exports = { createWorkflow, splitLongShot, CONFIG };

// 命令行使用
if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length < 3) {
    console.log('Usage: node workflow_generator.js <prompt> <seed> <filename> [startFrame] [duration] [sceneType]');
    console.log('  sceneType: ancient_palace | ancient_temple | modern | transition');
    process.exit(1);
  }

  const [prompt, seed, filename, startFrame, duration, sceneType] = args;
  const workflow = createWorkflow({
    prompt,
    seed: parseInt(seed),
    filename,
    startFrame: startFrame || null,
    duration: duration ? parseFloat(duration) : 5,
    sceneType: sceneType || 'ancient_palace'
  });

  console.log(JSON.stringify(workflow, null, 2));
}
