#!/usr/bin/env node
/**
 * Video Style Transfer - Analyze reference video and apply style to generated content
 * 
 * Usage: node style-transfer.js --content <content_video> --style <style_ref_video> --text "overlay text" --output out.mp4
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const https = require('https');
const { createCanvas, registerFont } = await import('canvas');

const args = process.argv.slice(2);
const options = {
  content: null,
  style: null,
  text: '',
  output: 'style_transfer_output.mp4',
  seconds: 8
};

for (let i = 0; i < args.length; i++) {
  if (args[i] === '--content' || args[i] === '-c') options.content = args[++i];
  if (args[i] === '--style' || args[i] === '-s') options.style = args[++i];
  if (args[i] === '--text' || args[i] === '-t') options.text = args[++i];
  if (args[i] === '--output' || args[i] === '-o') options.output = args[++i];
  if (args[i] === '--seconds' || args[i] === '-d') options.seconds = parseInt(args[++i]);
}

if (!options.content || !options.style) {
  console.log('Usage: node style-transfer.js --content <video> --style <ref_video> [--text "text"] [--output out.mp4]');
  process.exit(1);
}

console.log('='.repeat(60));
console.log('VIDEO STYLE TRANSFER');
console.log('='.repeat(60));

function run(cmd, opts = {}) {
  try {
    return execSync(cmd, { stdio: 'pipe', encoding: 'utf-8', ...opts });
  } catch (e) {
    console.log(`Warning: ${e.message}`);
    return null;
  }
}

// Step 1: Analyze reference video for style
console.log('\n[1/7] Analyzing reference video for style...');

const styleInfo = run(`ffprobe -v quiet -print_format json -show_format -show_streams "${options.style}"`);
let styleW = 480, styleH = 852, styleDur = 10;

if (styleInfo) {
  const parsed = JSON.parse(styleInfo);
  styleW = parsed.streams?.[0]?.width || 480;
  styleH = parsed.streams?.[0]?.height || 852;
  styleDur = parseFloat(parsed.format?.duration || 10);
  console.log(`  Style video: ${styleW}x${styleH}, ${styleDur.toFixed(1)}s`);
}

// Extract key frames from style reference
console.log('\n[2/7] Extracting style frames...');
const tempDir = os.tmpdir();
const framesDir = path.join(tempDir, 'style_frames');
run(`mkdir -p "${framesDir}"`);

// Extract frames at different points
const frameTimes = [0, styleDur * 0.3, styleDur * 0.6, styleDur * 0.9];
frameTimes.forEach((t, i) => {
  run(`ffmpeg -y -ss ${t} -i "${options.style}" -vframes 1 "${framesDir}/frame_${i}.jpg" 2>/dev/null`);
});
console.log(`  Extracted ${frameTimes.length} key frames`);

// Analyze text overlays in style reference
console.log('\n[3/7] Detecting text overlay style...');

// Use ffprobe to check for subtitles/text tracks
const styleAnalysis = run(`ffprobe -v quiet -print_format json -show_streams "${options.style}"`);
let textPosition = 'center'; // center, top, bottom
let textStyle = 'banner'; // banner, caption, None

if (styleAnalysis) {
  const parsed = JSON.parse(styleAnalysis);
  // Check aspect ratio for text position hints
  if (styleH > styleW) {
    // Vertical video - text usually at top or bottom
    textPosition = 'center'; 
    textStyle = 'banner';
  }
}

// Get content video info
console.log('\n[4/7] Analyzing content video...');
const contentInfo = run(`ffprobe -v quiet -print_format json -show_format -show_streams "${options.content}"`);
let contentW = 480, contentH = 852;

if (contentInfo) {
  const parsed = JSON.parse(contentInfo);
  contentW = parsed.streams?.[0]?.width || 480;
  contentH = parsed.streams?.[0]?.height || 852;
  console.log(`  Content video: ${contentW}x${contentH}`);
}

// Generate AI video from content
console.log('\n[5/7] Generating AI video with Sora...');

// Extract a frame from content video for Sora input
const contentFrame = path.join(tempDir, 'content_frame.jpg');
run(`ffmpeg -y -i "${options.content}" -vframes 1 "${contentFrame}" 2>/dev/null`);

// Analyze content for prompt
const contentAnalysis = run(`ffprobe -v quiet -print_format json -show_format "${options.content}"`);
let contentDur = 10;
if (contentAnalysis) {
  contentDur = parseFloat(JSON.parse(contentAnalysis).format?.duration || 10);
}

// Simple prompt based on content
const prompt = `Generate a video based on the reference. Vertical 9:16 format.`;

const soraCmd = `cd ~/.openclaw/workspace/skills/sora-video-gen/scripts && uv run generate_video.py \
  --prompt "${prompt}" \
  --input-image "${contentFrame}" \
  --filename "${tempDir}/ai_generated.mp4" \
  --seconds ${options.seconds} \
  --size 720x1280 2>&1`;

console.log('  Running Sora (this takes 1-2 min)...');
const soraResult = run(soraCmd);

let generatedVideo = path.join(tempDir, 'ai_generated.mp4');

if (!fs.existsSync(generatedVideo)) {
  console.log('  Sora generation failed, using content video instead');
  // Convert content to vertical
  generatedVideo = path.join(tempDir, 'content_vertical.mp4');
  run(`ffmpeg -y -i "${options.content}" -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:black" -c:v libx264 -crf 23 -c:a aac "${generatedVideo}" 2>/dev/null`);
}

// Get generated video info
const genInfo = run(`ffprobe -v quiet -print_format json -show_streams "${generatedVideo}"`);
let genW = 720, genH = 1280;
if (genInfo) {
  const parsed = JSON.parse(genInfo);
  genW = parsed.streams?.[0]?.width || 720;
  genH = parsed.streams?.[0]?.height || 1280;
}
console.log(`  Generated: ${genW}x${genH}`);

// Step 6: Apply style to generated video
console.log('\n[6/7] Applying style to generated video...');

// Download emoji for text overlay
const emojiRegex = /[\u{1F300}-\u{1F9FF}]|[\u{1F600}-\u{1F64F}]|[\u{1F680}-\u{1F6FF}]/gu;
const emojis = options.text.match(emojiRegex) || [];
const uniqueEmojis = [...new Set(emojis)];

const emojiFiles = [];
for (const emoji of uniqueEmojis) {
  const codePoints = [...emoji].map(c => c.codePointAt(0).toString(16));
  const TwemojiId = codePoints.join('-');
  const emojiPath = path.join(tempDir, `emoji_${TwemojiId}.png`);
  
  const emojiUrl = `https://abs.twimg.com/emoji/v2/72x72/${TwemojiId}.png`;
  
  // Download with curl
  run(`curl -L -o "${emojiPath}" "${emojiUrl}" 2>/dev/null`);
  
  if (fs.existsSync(emojiPath)) {
    emojiFiles.push({ emoji, path: emojiPath });
  }
}

// Generate text overlay with style matching reference
const textOnly = options.text.replace(emojiRegex, '').trim();

// Create text with banner style (like the reference)
function createTextCanvas(text, width, height, style = 'banner') {
  const canvas = createCanvas(width, height);
  const ctx = canvas.getContext('2d');
  
  // Transparent background
  ctx.clearRect(0, 0, width, height);
  
  if (style === 'banner') {
    // Black banner across center (like the reference)
    const bannerH = 70;
    const bannerY = (height - bannerH) / 2;
    
    ctx.fillStyle = 'rgba(0, 0, 0, 0.8)';
    ctx.fillRect(20, bannerY, width - 40, bannerH);
    
    // Text
    ctx.fillStyle = 'white';
    ctx.font = 'bold 28px Helvetica';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, width / 2, height / 2);
  } else {
    // Simple bottom text
    ctx.fillStyle = 'rgba(0, 0, 0, 0.6)';
    ctx.fillRect(20, height - 80, width - 40, 60);
    
    ctx.fillStyle = 'white';
    ctx.font = 'bold 24px Helvetica';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, width / 2, height - 50);
  }
  
  return canvas.toBuffer('image/png');
}

const textPngPath = path.join(tempDir, 'text_overlay.png');
if (textOnly) {
  const textBuffer = createTextCanvas(textOnly, genW, genH, textStyle);
  fs.writeFileSync(textPngPath, textBuffer);
  console.log(`  Text overlay created: ${textStyle} style`);
}

// Composite with moviepy
console.log('\n[7/7] Compositing final video...');

const pyCode = `
from moviepy import VideoFileClip, ImageClip, CompositeVideoClip
import os

clip = VideoFileClip("${generatedVideo.replace(/\\\\/g, '\\\\\\\\')}")

clips = [clip]
`;

let fullPyCode = pyCode;

// Add text overlay
if (textOnly && fs.existsSync(textPngPath)) {
  fullPyCode += `
text_clip = ImageClip("${textPngPath.replace(/\\\\/g, '\\\\\\\\')}")
text_clip = text_clip.with_position(("center", "center")).with_duration(clip.duration)
clips.append(text_clip)
`;
}

// Add emoji overlays
let emojiX = genW - 80;
for (const { path: ep } of emojiFiles) {
  fullPyCode += `
emoji_clip = ImageClip("${ep.replace(/\\\\/g, '\\\\\\\\')}")
emoji_clip = emoji_clip.with_position((${emojiX}, ${genH - 100})).with_duration(clip.duration)
clips.append(emoji_clip)
`;
  emojiX -= 50;
}

fullPyCode += `
final = CompositeVideoClip(clips)
final.write_videofile("${options.output.replace(/\\\\/g, '\\\\\\\\')}", fps=24, codec='libx264')
print("Done!")
`;

const pyScriptPath = path.join(tempDir, 'composite.py');
fs.writeFileSync(pyScriptPath, fullPyCode);

run(`/usr/bin/python3 "${pyScriptPath}"`);

// Cleanup temp files
try { fs.unlinkSync(contentFrame); } catch {}
try { fs.unlinkSync(textPngPath); } catch {}
for (const { path: ep } of emojiFiles) {
  try { fs.unlinkSync(ep); } catch {}
}

console.log('\n' + '='.repeat(60));
console.log(`Output: ${options.output}`);
console.log('='.repeat(60));
