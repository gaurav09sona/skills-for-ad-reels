// 小红书「数据看板 → 笔记数据」抓全表（默认近30天，10条/页，点页码翻页）
// 结果：window.__xd = [[笔记基础信息, 曝光, 观看, 封面点击率, 点赞, 评论, 收藏, 涨粉, 分享, 人均观看时长, 弹幕, 操作], ...]
// 分段输出：window.__xdFmt(0, 15)
const out = new Map();
const grab = () => document.querySelectorAll('tbody tr').forEach(tr => {
  const td = [...tr.children].map(e => e.innerText.trim().replace(/\s+/g, ' '));
  if (td.length > 5 && td[0]) out.set(td[0], td);
});
await new Promise(s => setTimeout(s, 1500));
grab();
for (let p = 2; p <= 30; p++) {
  const pg = [...document.querySelectorAll('.d-pagination-page')]
    .find(e => e.innerText.trim().split('\n')[0] === String(p));
  if (!pg) break;
  pg.click();
  await new Promise(s => setTimeout(s, 2200));
  grab();
}
window.__xd = [...out.values()];
window.__xdFmt = (a, b) => window.__xd.slice(a, b).map((t, i) => {
  const m = t[0].match(/发布于(\d{4}-)?(\d{2}-\d{2} ?\d{2}:\d{2})/);
  return [i + a, m ? m[2] : '', t.slice(1, 11).join('/'),
    t[0].replace(/发布于.*/, '').replace(/[^一-龥A-Za-z0-9 ，.?？!！]/g, '').slice(0, 16)].join('|');
}).join('\n');
window.__xd.length;
