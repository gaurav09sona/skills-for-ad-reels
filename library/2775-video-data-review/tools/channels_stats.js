// 视频号「数据中心 → 视频数据 → 单篇视频」抓全表（先手动选好日期范围，例如近30天）
// 结果：window.__cs = [[视频, 发布时间, 完播率, 平均播放时长, 播放, 爱心, 点赞, 评论, 关注, 分享, 转发聊天和朋友圈], ...]
// 分段输出：window.__csFmt(0, 20)
const r = document.querySelector('wujie-app')?.shadowRoot || document;
const out = new Map();
for (let p = 0; p < 10; p++) {
  await new Promise(s => setTimeout(s, 1500));
  r.querySelectorAll('tbody tr').forEach(tr => {
    const td = [...tr.children].map(e => e.innerText.trim().replace(/\s+/g, ' '));
    if (td.length > 8 && td[0]) out.set(td[0] + td[1], td.slice(0, 11));
  });
  const nb = [...r.querySelectorAll('[class*=pagination] button, [class*=pagination] a')]
    .find(b => b.innerText.trim() === '下一页');
  if (!nb || nb.disabled || /disabled/.test(nb.className)) break;
  nb.click();
}
window.__cs = [...out.values()];
window.__csFmt = (a, b) => window.__cs.slice(a, b).map((t, i) => [
  i + a, t[1], t.slice(2, 11).join('/'),
  t[0].replace(/https?:\S+/g, '').replace(/[^一-龥A-Za-z0-9 ，.]/g, '').slice(0, 16)
].join('|')).join('\n');
window.__cs.length;
