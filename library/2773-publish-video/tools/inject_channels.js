// 视频号助手：把 serve_files.py 提供的本地文件放进 wujie 沙箱里的 <input type=file>，并等它真正开始上传。
// 用法：改好 CONFIG，整段交给 javascript_tool 执行。视频和封面都用这一个脚本（KIND 区分）。
// 2026-10-10 实测要点：
//   - File / DataTransfer / Event 必须用 wujie 沙箱 realm（iframe[name] 的 contentWindow）创建，用主页面的不行。
//   - 只有标签页处于前台（document.visibilityState === 'visible'）时，视频号才会处理注入的视频；
//     后台标签页（hidden）里注入后会一直卡住，直到用户切到这个标签页才开始上传。截图不会让标签页变成 visible。
//   - 每次页面加载只注入一次；注入失败要先刷新页面再试，不要在同一页面上反复注入。
//   - 视频开始上传的标志是沙箱 realm 里出现 applyuploaddfs 请求（通常 1 秒内）。

// ---- CONFIG ----------------------------------------------------------------
const BASE = 'http://127.0.0.1:8765/';                       // serve_files.py 的地址（一个项目一个端口）
const FILE = '车门把手为什么不能藏起来.mp4';                  // 相对 deliverables/ 的路径，封面如 'covers/cover_3x4.png'
const KIND = 'video';                                        // 'video' 或 'image'
// ---------------------------------------------------------------------------

if (document.visibilityState !== 'visible')
  throw new Error('标签页不在前台（visibilityState=' + document.visibilityState + '），视频号不会处理注入的文件。只保留一个视频号标签页，或请用户切到这个标签页。');
const root = document.querySelector('wujie-app')?.shadowRoot;
const W = document.querySelector('iframe[name]')?.contentWindow;
if (!root || !W) throw new Error('页面还没初始化完（找不到 wujie-app / 沙箱 iframe），等“页面初始化中”消失后再执行');
const inputs = [...root.querySelectorAll('input[type=file]')];
const inp = KIND === 'video' ? inputs.find(i => /video/.test(i.accept)) : inputs.filter(i => /image/.test(i.accept)).pop();
if (!inp) throw new Error('找不到 file input：' + JSON.stringify(inputs.map(i => i.accept)));

const fr = document.createElement('iframe'); fr.style.display = 'none'; document.body.appendChild(fr);
const XHR = fr.contentWindow.XMLHttpRequest;                 // 干净的原生 XHR，绕开平台对 XHR 的包装
const blob = await new Promise((ok, no) => {
  const x = new XHR(); x.open('GET', BASE + FILE.split('/').map(encodeURIComponent).join('/')); x.responseType = 'blob'; x.timeout = 120000;
  x.onload = () => x.status === 200 ? ok(x.response) : no(new Error(FILE + ': HTTP ' + x.status));
  x.onerror = () => no(new Error(FILE + ': 网络错误（检查本地网络访问权限）')); x.ontimeout = () => no(new Error(FILE + ': 超时')); x.send();
});
fr.remove();
const name = FILE.split('/').pop();
const type = name.endsWith('.mp4') ? 'video/mp4' : name.endsWith('.png') ? 'image/png' : 'image/jpeg';
const dt = new W.DataTransfer(); dt.items.add(new W.File([blob], name, { type, lastModified: Date.now() }));
inp.files = dt.files; inp.dispatchEvent(new W.Event('change', { bubbles: true }));

let started = null;
if (KIND === 'video') {
  const t0 = Date.now();
  while (Date.now() - t0 < 60000) {
    await new Promise(r => setTimeout(r, 1000));
    if (W.performance.getEntriesByType('resource').some(e => /applyupload/.test(e.name))) { started = ((Date.now() - t0) / 1000) + 's'; break; }
  }
}
({ file: name, MB: (blob.size / 1e6).toFixed(1), visibility: document.visibilityState, uploadStartedAfter: KIND === 'video' ? (started || '60 秒内没开始，刷新页面后重试') : 'n/a（封面：截图确认弹窗里已换成新图）' });
