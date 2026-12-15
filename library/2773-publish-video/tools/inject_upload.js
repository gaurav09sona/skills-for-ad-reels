// Put local files (served by serve_files.py) into a page's <input type="file">, as if the user had picked them.
// Paste into javascript_tool after replacing the three CONFIG values.
// Verified on 小红书创作服务平台 (2026-10-05): the video upload starts and the form appears.
// 抖音创作者中心 (2026-10-10): works for the video input.
// 视频号助手: use tools/inject_channels.js instead (needs the wujie sandbox realm and a visible tab).
//
// Why not the browser's file_upload tool: it caps one call at 10 MB, and our videos are 40–70 MB.
// Why an iframe XHR: both platforms wrap window.fetch / XMLHttpRequest; a blank iframe has clean natives.

// ---- CONFIG ----------------------------------------------------------------
const BASE = 'http://127.0.0.1:8765/';               // printed by serve_files.py
const FILES = ['用光开关大脑.mp4'];                    // paths relative to deliverables/, in order
const PICK = i => i.accept.includes('video');          // which file input: a predicate on the element
// ---------------------------------------------------------------------------

const roots = [document, ...[...document.querySelectorAll('*')].filter(e => e.shadowRoot).map(e => e.shadowRoot)];
const inputs = roots.flatMap(r => [...r.querySelectorAll('input[type=file]')]);
const input = inputs.find(PICK);
if (!input) throw new Error('no matching file input; found: ' + JSON.stringify(inputs.map(i => i.accept)));

const fr = document.createElement('iframe'); fr.style.display = 'none'; document.body.appendChild(fr);
const XHR = fr.contentWindow.XMLHttpRequest;
const get = p => new Promise((ok, no) => {
  const x = new XHR(); x.open('GET', BASE + p.split('/').map(encodeURIComponent).join('/')); x.responseType = 'blob';
  x.onload = () => x.status === 200 ? ok(x.response) : no(new Error(p + ': HTTP ' + x.status));
  x.onerror = () => no(new Error(p + ': network error')); x.send();
});
const dt = new DataTransfer();
for (const p of FILES) {
  const b = await get(p), name = p.split('/').pop();
  const type = b.type || (name.endsWith('.mp4') ? 'video/mp4' : name.endsWith('.png') ? 'image/png' : 'image/jpeg');
  dt.items.add(new File([b], name, { type, lastModified: Date.now() }));
}
fr.remove();
input.files = dt.files;
input.dispatchEvent(new Event('input', { bubbles: true }));
input.dispatchEvent(new Event('change', { bubbles: true }));
({ injected: [...dt.files].map(f => `${f.name} ${(f.size / 1e6).toFixed(1)}MB`), accept: input.accept, multiple: input.multiple });
