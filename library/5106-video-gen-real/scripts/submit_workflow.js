#!/usr/bin/env node
/**
 * ComfyUI 工作流提交器（带重试 + 自动下载）
 */

const http = require('http');
const fs = require('fs');
const { execSync } = require('child_process');

const COMFYUI_URL = 'http://YOUR_COMFYUI_HOST:8188';
const COMFYUI_HOST = 'YOUR_COMFYUI_HOST';
const DOWNLOAD_DIR = process.env.DOWNLOAD_DIR || '/data/20260412_流程测试/raw';

// 超时设置（毫秒）
const TIMEOUT = {
  high: 45 * 60 * 1000,
  medium: 25 * 60 * 1000,
  low: 15 * 60 * 1000
};

async function submitWorkflow(workflow) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify(workflow);
    const options = {
      hostname: 'YOUR_COMFYUI_HOST',
      port: 8188,
      path: '/prompt',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(data)
      }
    };

    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        try {
          const result = JSON.parse(body);
          if (result.prompt_id) {
            resolve(result.prompt_id);
          } else {
            reject(new Error('No prompt_id returned: ' + body));
          }
        } catch (e) {
          reject(e);
        }
      });
    });

    req.on('error', reject);
    req.write(data);
    req.end();
  });
}

async function checkStatus(promptId) {
  return new Promise((resolve, reject) => {
    http.get(`${COMFYUI_URL}/history/${promptId}`, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try {
          const history = JSON.parse(data);
          if (history[promptId]) {
            resolve(history[promptId].status?.status_str || 'unknown');
          } else {
            resolve('pending');
          }
        } catch (e) {
          reject(e);
        }
      });
    }).on('error', reject);
  });
}

async function getOutput(promptId) {
  return new Promise((resolve, reject) => {
    http.get(`${COMFYUI_URL}/history/${promptId}`, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try {
          const history = JSON.parse(data);
          const entry = history[promptId];
          if (entry?.outputs) {
            const videos = [];
            Object.values(entry.outputs).forEach(output => {
              if (output.videos) {
                output.videos.forEach(v => videos.push(v.filename || v.name));
              }
              if (output.gifs) {
                output.gifs.forEach(v => videos.push(v.filename || v.name));
              }
            });
            resolve(videos);
          } else {
            resolve([]);
          }
        } catch (e) {
          reject(e);
        }
      });
    }).on('error', reject);
  });
}

function downloadVideo(remoteFilename, shotName, downloadDir) {
  try {
    const dest = `${downloadDir}/${shotName}.mp4`;
    // Search in ComfyUI output directory
    const findCmd = `sshpass -p 'YOUR_PASSWORD' ssh root@${COMFYUI_HOST} "find /path/to/ComfyUI/output -name '${remoteFilename}' -o -name '${shotName}*.mp4'" 2>/dev/null`;
    console.log(`  🔍 查找远程文件: ${remoteFilename}`);
    let remotePath;
    try {
      remotePath = execSync(findCmd, { encoding: 'utf8' }).trim().split('\n')[0];
    } catch (e) {
      console.warn(`  ⚠️ find 失败: ${e.message}`);
      remotePath = null;
    }

    if (!remotePath || remotePath.length === 0) {
      // Try default output pattern
      remotePath = `/path/to/ComfyUI/output/${remoteFilename}`;
      const checkCmd = `sshpass -p 'YOUR_PASSWORD' ssh root@${COMFYUI_HOST} "ls -la ${remotePath}" 2>/dev/null`;
      try {
        execSync(checkCmd, { encoding: 'utf8' });
      } catch (e) {
        // Try alternative path
        remotePath = `/path/to/ComfyUI/output/${shotName}_00001.mp4`;
        const checkCmd2 = `sshpass -p 'YOUR_PASSWORD' ssh root@${COMFYUI_HOST} "ls -la ${remotePath}" 2>/dev/null`;
        try {
          execSync(checkCmd2, { encoding: 'utf8' });
        } catch (e2) {
          // Try listing all matching files
          const lsCmd = `sshpass -p 'YOUR_PASSWORD' ssh root@${COMFYUI_HOST} "ls -1t /path/to/ComfyUI/output/ | grep '${shotName}' | head -1"`;
          try {
            const latest = execSync(lsCmd, { encoding: 'utf8' }).trim();
            if (latest) {
              remotePath = `/path/to/ComfyUI/output/${latest}`;
              console.log(`  ✅ 找到最新文件: ${latest}`);
            } else {
              throw new Error('No matching file found');
            }
          } catch (e3) {
            console.error(`  ❌ 无法找到远程文件: ${remoteFilename}`);
            throw e3;
          }
        }
      }
    }

    console.log(`  📥 下载: ${remotePath} -> ${dest}`);
    const scpCmd = `sshpass -p 'YOUR_PASSWORD' scp root@${COMFYUI_HOST}:"${remotePath}" "${dest}"`;
    execSync(scpCmd, { encoding: 'utf8', stdio: 'inherit' });
    
    // Verify download
    if (fs.existsSync(dest)) {
      const size = fs.statSync(dest).size;
      console.log(`  ✅ 下载完成: ${dest} (${size}B)`);
      return dest;
    } else {
      throw new Error('Download failed - file not found locally');
    }
  } catch (e) {
    console.error(`  ❌ 下载失败: ${e.message}`);
    throw e;
  }
}

async function clearQueue() {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify({ clear: true });
    const options = {
      hostname: 'YOUR_COMFYUI_HOST',
      port: 8188,
      path: '/queue',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(data)
      }
    };

    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => resolve());
    });

    req.on('error', reject);
    req.write(data);
    req.end();
  });
}

async function waitForCompletion(promptId, timeoutMs) {
  const startTime = Date.now();
  const checkInterval = 10000;

  while (Date.now() - startTime < timeoutMs) {
    const status = await checkStatus(promptId);
    
    if (status === 'success') {
      return 'success';
    } else if (status === 'error') {
      return 'error';
    }
    
    await new Promise(resolve => setTimeout(resolve, checkInterval));
  }
  
  return 'timeout';
}

async function submitWithRetry(workflow, shotName, quality = 'high') {
  const maxRetries = 3;
  const qualities = ['high', 'medium', 'low'];
  const qualityIndex = qualities.indexOf(quality);
  
  let lastPromptId = null;
  
  for (let attempt = 0; attempt < maxRetries; attempt++) {
    const currentQuality = qualities[Math.min(qualityIndex + attempt, 2)];
    const timeout = TIMEOUT[currentQuality];
    
    console.log(`\n[镜头 ${shotName}] 尝试 ${attempt + 1}/${maxRetries}`);
    console.log(`  质量: ${currentQuality}, 超时: ${timeout/1000}秒`);
    
    try {
      if (lastPromptId) {
        console.log(`  🔍 检查旧任务 ${lastPromptId.substring(0, 8)} 状态...`);
        const oldStatus = await checkStatus(lastPromptId);
        if (oldStatus === 'success') {
          const videos = await getOutput(lastPromptId);
          console.log(`  ✅ 旧任务已完成: ${videos[0]}`);
          downloadVideo(videos[0], shotName, DOWNLOAD_DIR);
          return { success: true, video: videos[0], quality: currentQuality };
        } else if (oldStatus === 'pending' || oldStatus === 'running') {
          console.log(`  ⏳ 旧任务仍在运行，继续等待...`);
          const extraResult = await waitForCompletion(lastPromptId, timeout);
          if (extraResult === 'success') {
            const videos = await getOutput(lastPromptId);
            console.log(`  ✅ 旧任务最终完成: ${videos[0]}`);
            downloadVideo(videos[0], shotName, DOWNLOAD_DIR);
            return { success: true, video: videos[0], quality: currentQuality };
          } else if (extraResult === 'timeout') {
            console.log(`  ⏳ 仍在运行，最后一轮等待...`);
            const finalResult = await waitForCompletion(lastPromptId, timeout);
            if (finalResult === 'success') {
              const videos = await getOutput(lastPromptId);
              console.log(`  ✅ 旧任务最终完成: ${videos[0]}`);
              downloadVideo(videos[0], shotName, DOWNLOAD_DIR);
              return { success: true, video: videos[0], quality: currentQuality };
            }
            console.log(`  🔄 等待超时，清空队列...`);
            await clearQueue();
            await new Promise(resolve => setTimeout(resolve, 10000));
            lastPromptId = null;
          }
        }
      }

      const promptId = await submitWorkflow(workflow);
      lastPromptId = promptId;
      console.log(`  提交成功: ${promptId.substring(0, 8)}`);
      
      const result = await waitForCompletion(promptId, timeout);
      
      if (result === 'success') {
        const videos = await getOutput(promptId);
        console.log(`  ✅ 成功: ${videos[0]}`);
        downloadVideo(videos[0], shotName, DOWNLOAD_DIR);
        return { success: true, video: videos[0], quality: currentQuality };
      } else if (result === 'error') {
        console.log(`  ❌ 生成失败`);
      } else {
        console.log(`  ⏰ 超时（任务可能仍在运行，下次检查）`);
      }
    } catch (e) {
      console.log(`  ❌ 错误: ${e.message}`);
    }
  }
  
  return { success: false, error: 'Max retries exceeded' };
}

module.exports = { 
  submitWorkflow, 
  checkStatus, 
  getOutput, 
  clearQueue, 
  waitForCompletion,
  submitWithRetry,
  TIMEOUT
};

if (require.main === module) {
  const workflowFile = process.argv[2];
  const shotName = process.argv[3] || 'test';
  const quality = process.argv[4] || 'high';
  const downloadDir = process.argv[5] || DOWNLOAD_DIR;
  
  if (!workflowFile) {
    console.log('Usage: node submit_workflow.js <workflow.json> [shotName] [quality] [downloadDir]');
    process.exit(1);
  }

  const workflow = JSON.parse(fs.readFileSync(workflowFile, 'utf8'));
  submitWithRetry(workflow, shotName, quality)
    .then(result => {
      console.log('\n结果:', JSON.stringify(result, null, 2));
      if (result.success && !fs.existsSync(`${downloadDir}/${shotName}.mp4`)) {
        console.log('⚠️ 文件未下载到本地！');
        process.exit(1);
      }
    })
    .catch(e => {
      console.error('Error:', e.message);
      process.exit(1);
    });
}