import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import net from "node:net";
import { spawn } from "node:child_process";
import { pathToFileURL } from "node:url";

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function chromeCandidates() {
  const vars = [process.env.PROGRAMFILES, process.env["PROGRAMFILES(X86)"], process.env.LOCALAPPDATA].filter(Boolean);
  return [
    process.env.CHROME_PATH,
    ...vars.flatMap((base) => [
      path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
      path.join(base, "Chromium", "Application", "chrome.exe")
    ]),
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
  ].filter(Boolean);
}

function findChrome() {
  const found = chromeCandidates().find((candidate) => fs.existsSync(candidate));
  if (!found) throw new Error("没有找到 Chrome。可通过 CHROME_PATH 指定 chrome.exe");
  return found;
}

async function findFreePort() {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.unref();
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const address = server.address();
      server.close(() => resolve(address.port));
    });
  });
}

async function waitForJson(url, timeoutMs = 15000) {
  const deadline = Date.now() + timeoutMs;
  let lastError;
  while (Date.now() < deadline) {
    try {
      const response = await fetch(url);
      if (response.ok) return await response.json();
    } catch (error) {
      lastError = error;
    }
    await sleep(100);
  }
  throw new Error(`Chrome 调试端口启动超时: ${lastError?.message || url}`);
}

class CdpConnection {
  constructor(url) {
    this.nextId = 1;
    this.pending = new Map();
    this.ws = new WebSocket(url);
  }

  async open() {
    await new Promise((resolve, reject) => {
      this.ws.addEventListener("open", resolve, { once: true });
      this.ws.addEventListener("error", reject, { once: true });
    });
    this.ws.addEventListener("message", (event) => {
      const message = JSON.parse(event.data);
      if (!message.id) return;
      const pending = this.pending.get(message.id);
      if (!pending) return;
      this.pending.delete(message.id);
      if (message.error) pending.reject(new Error(message.error.message));
      else pending.resolve(message.result);
    });
  }

  send(method, params = {}, sessionId) {
    const id = this.nextId++;
    const payload = { id, method, params };
    if (sessionId) payload.sessionId = sessionId;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify(payload));
    });
  }

  close() {
    this.ws.close();
  }
}

export async function openAnimation(htmlPath, options = {}) {
  const width = options.width ?? 2048;
  const height = options.height ?? 1536;
  const port = await findFreePort();
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "svg-broll-chrome-"));
  const chrome = spawn(findChrome(), [
    "--headless=new",
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profile}`,
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-background-networking",
    "--disable-extensions",
    "--disable-sync",
    "--hide-scrollbars",
    "--force-device-scale-factor=1",
    "--remote-allow-origins=*",
    "about:blank"
  ], { stdio: "ignore", windowsHide: true });

  let cdp;
  async function removeTemporaryProfile() {
    const safePrefix = path.join(os.tmpdir(), "svg-broll-chrome-");
    if (!path.resolve(profile).startsWith(path.resolve(safePrefix))) return;
    await sleep(350);
    try {
      fs.rmSync(profile, { recursive: true, force: true, maxRetries: 8, retryDelay: 150 });
    } catch (error) {
      console.warn(`临时浏览器目录稍后由系统清理：${error.code || error.message}`);
    }
  }
  try {
    const version = await waitForJson(`http://127.0.0.1:${port}/json/version`);
    cdp = new CdpConnection(version.webSocketDebuggerUrl);
    await cdp.open();
    const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
    await cdp.send("Page.enable", {}, sessionId);
    await cdp.send("Runtime.enable", {}, sessionId);
    await cdp.send("Emulation.setDeviceMetricsOverride", {
      width, height, deviceScaleFactor: 1, mobile: false,
      screenWidth: width, screenHeight: height
    }, sessionId);
    await cdp.send("Page.navigate", { url: pathToFileURL(path.resolve(htmlPath)).href }, sessionId);

    const deadline = Date.now() + 20000;
    while (Date.now() < deadline) {
      const result = await cdp.send("Runtime.evaluate", {
        expression: "document.readyState === 'complete' && Boolean(window.__SVG_BROLL__)",
        returnByValue: true
      }, sessionId);
      if (result.result?.value === true) break;
      await sleep(100);
    }
    const ready = await cdp.send("Runtime.evaluate", {
      expression: "Boolean(window.__SVG_BROLL__)",
      returnByValue: true
    }, sessionId);
    if (!ready.result?.value) throw new Error("动画页未提供 window.__SVG_BROLL__");

    async function seek(ms) {
      const expression = `(async()=>{await document.fonts?.ready;window.__SVG_BROLL__.pause();window.__SVG_BROLL__.seek(${Number(ms)});return window.__SVG_BROLL__.durationMs})()`;
      const result = await cdp.send("Runtime.evaluate", {
        expression, awaitPromise: true, returnByValue: true
      }, sessionId);
      if (result.exceptionDetails) throw new Error("执行动画 seek() 失败");
      await sleep(35);
      return result.result?.value;
    }

    async function capture(ms, outputPath) {
      await seek(ms);
      const result = await cdp.send("Page.captureScreenshot", {
        format: "png",
        captureBeyondViewport: false,
        fromSurface: true
      }, sessionId);
      fs.mkdirSync(path.dirname(outputPath), { recursive: true });
      fs.writeFileSync(outputPath, Buffer.from(result.data, "base64"));
    }

    async function close() {
      try { await cdp.send("Browser.close"); } catch {}
      cdp.close();
      if (!chrome.killed) chrome.kill();
      await removeTemporaryProfile();
    }

    return { capture, seek, close };
  } catch (error) {
    try { cdp?.close(); } catch {}
    if (!chrome.killed) chrome.kill();
    await removeTemporaryProfile();
    throw error;
  }
}
