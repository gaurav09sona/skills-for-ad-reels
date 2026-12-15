#!/usr/bin/env node
/**
 * 火山引擎 Seed ASR 2.0 转录适配器 —— ElevenLabs/vtake 的替代 provider。
 *
 * 产出和 `vtake transcribe` **完全相同**的 transcript.json 形状，让下游
 * （detect.py 去口水词 / build-timeline 排卡片）零改动直接吃：
 *   { segments:[{text,start,end}], words:[{word,text,start,end}], raw:<volc result> }
 *   —— 时间一律秒。
 *
 * 本地优先：音频走 base64 塞进请求体，**不需要公网 URL**。顺手用 ffmpeg 把音频
 * 重采样到 16k 单声道 16bit（火山中文识别的推荐输入），再 base64。
 *
 * 用法:
 *   node transcribe.js --audio <audio.mp3> --out-dir <WORK> [--lang zh-CN]
 * 环境变量（key 只走 env，不写进代码/不进 git —— 安全红线）:
 *   VOLC_ASR_API_KEY     必填，火山语音识别 API Key（X-Api-Key）
 *   VOLC_ASR_RESOURCE_ID 选填，默认 volc.seedasr.auc
 *   VOLC_ASR_MODEL       选填，默认 bigmodel
 * 纯 node stdlib（https / fs / crypto / child_process）+ 系统 ffmpeg。
 */
'use strict';
const fs = require('fs');
const path = require('path');
const https = require('https');
const crypto = require('crypto');
const { spawnSync } = require('child_process');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : def;
}
const AUDIO = path.resolve(arg('audio', ''));
const OUT = path.resolve(arg('out-dir', '.'));
const LANG = arg('lang', 'zh-CN');
const FROM_RESULT = arg('from-result', ''); // skip API, re-convert an existing volcengine_result.json
const API_KEY = process.env.VOLC_ASR_API_KEY || process.env.VOLCENGINE_API_KEY || '';
const RESOURCE_ID = process.env.VOLC_ASR_RESOURCE_ID || 'volc.seedasr.auc';
const MODEL = process.env.VOLC_ASR_MODEL || 'bigmodel';

const SUBMIT = 'https://openspeech.bytedance.com/api/v3/auc/bigmodel/submit';
const QUERY = 'https://openspeech.bytedance.com/api/v3/auc/bigmodel/query';

function die(msg) { console.error('❌ ' + msg); process.exit(1); }
if (FROM_RESULT) {
  write(JSON.parse(fs.readFileSync(path.resolve(FROM_RESULT), 'utf8')));
  process.exit(0);
}
if (!API_KEY) die('未设置 VOLC_ASR_API_KEY（火山语音识别 API Key）。export 它再跑。');
if (!fs.existsSync(AUDIO)) die('找不到音频: ' + AUDIO);

// 1) ffmpeg → 16k mono 16bit wav（火山中文推荐输入），base64
function to16kWav(src) {
  const tmp = path.join(OUT, '.volc-16k.wav');
  const r = spawnSync('ffmpeg', ['-y', '-i', src, '-ar', '16000', '-ac', '1',
    '-c:a', 'pcm_s16le', tmp], { encoding: 'utf8' });
  if (r.status !== 0) { console.error(r.stderr || ''); die('ffmpeg 重采样失败'); }
  return tmp;
}

function req(url, headers, bodyObj) {
  return new Promise((resolve, reject) => {
    const data = Buffer.from(JSON.stringify(bodyObj));
    const u = new URL(url);
    const r = https.request({
      method: 'POST', hostname: u.hostname, path: u.pathname,
      headers: { 'Content-Type': 'application/json', 'Content-Length': data.length, ...headers },
    }, res => {
      let buf = '';
      res.on('data', c => (buf += c));
      res.on('end', () => {
        let json = null; try { json = JSON.parse(buf); } catch {}
        resolve({ status: res.headers['x-api-status-code'], json, raw: buf });
      });
    });
    r.on('error', reject);
    r.write(data); r.end();
  });
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
  const reqId = crypto.randomBytes(16).toString('hex');
  const headers = {
    'X-Api-Key': API_KEY, 'X-Api-Resource-Id': RESOURCE_ID,
    'X-Api-Request-Id': reqId, 'X-Api-Sequence': '-1',
  };

  const wav = to16kWav(AUDIO);
  const b64 = fs.readFileSync(wav).toString('base64');
  fs.unlinkSync(wav);

  console.log(`🎤 提交火山 Seed ASR（${RESOURCE_ID}）reqId=${reqId} …`);
  const sub = await req(SUBMIT, headers, {
    user: { uid: 'interflow' },
    audio: { data: b64, format: 'wav', codec: 'raw', rate: 16000, bits: 16, channel: 1, language: LANG },
    request: { model_name: MODEL, enable_itn: true, enable_punc: true, show_utterances: true },
  });
  if (sub.status && sub.status !== '20000000')
    die(`提交失败 x-api-status-code=${sub.status} ${sub.raw.slice(0, 300)}`);

  console.log('⏳ 等待转录…');
  let result = null;
  for (let i = 0; i < 180; i++) {
    await sleep(2000);
    const q = await req(QUERY, headers, {});
    const utt = q.json && (q.json.result?.utterances || q.json.utterances);
    if (Array.isArray(utt)) { result = q.json; break; }
    if (q.status && !['20000001', '20000002', undefined].includes(q.status) && q.status !== '20000000')
      die(`转录失败 x-api-status-code=${q.status} ${q.raw.slice(0, 300)}`);
    process.stdout.write('.');
  }
  if (!result) die('超时，任务未完成');
  process.stdout.write('\n');

  write(result);
}

function write(result) {
  const utterances = result.result?.utterances || result.utterances || [];
  const words = [], segments = [];
  let skipped = 0;
  for (const u of utterances) {
    const segWords = [];
    for (const w of u.words || []) {
      const text = String(w.text || '').trim();
      const s = Number(w.start_time), e = Number(w.end_time);
      if (!text || s < 0 || e < 0) { skipped++; continue; }
      const word = { word: text, text, start: s / 1000, end: e / 1000 };
      words.push(word); segWords.push(word);
    }
    if (segWords.length) {
      segments.push({ text: (u.text || segWords.map(x => x.word).join('')).trim(),
        start: segWords[0].start, end: segWords[segWords.length - 1].end });
    } else if (u.text) {
      segments.push({ text: String(u.text).trim(),
        start: Number(u.start_time || 0) / 1000, end: Number(u.end_time || 0) / 1000 });
    }
  }
  if (!words.length) die('结果里没有词级时间戳（utterances[].words 为空）—— 检查 show_utterances 是否生效');

  const transcript = { segments, words, raw: result.result || result };
  fs.writeFileSync(path.join(OUT, 'transcript.json'), JSON.stringify(transcript, null, 2));
  fs.writeFileSync(path.join(OUT, 'volcengine_result.json'), JSON.stringify(result, null, 2));
  console.log(`✅ transcript.json — ${words.length} 词 / ${segments.length} 段` +
    (skipped ? `（过滤 ${skipped} 个无效时间戳 token）` : ''));
}

main().catch(e => die(e.message));
