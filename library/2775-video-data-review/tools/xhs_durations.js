// 小红书「笔记管理」滚动加载卡片，取每篇的发布时间、视频时长（无时长 = 图文）、标题
// 改 LIMIT 控制要取的篇数（覆盖数据看板里那些笔记即可）
const LIMIT = 60;
const seen = new Map();
const grab = () => document.querySelectorAll('.note-card').forEach(c => {
  const title = c.querySelector('.note-card__title')?.innerText.trim() || '';
  const lines = c.innerText.split('\n');
  const date = (lines.find(l => /^\d{4}-\d{2}-\d{2}/.test(l)) || '').slice(5, 16);
  const dur = lines.find(l => /^\d{1,2}:\d{2}$/.test(l)) || '图文';
  seen.set(title + date, date + '|' + dur + '|' + title.replace(/[^一-龥A-Za-z0-9]/g, '').slice(0, 12));
});
const sc = (() => { let n = document.querySelector('.note-card');
  while (n) { if (n.scrollHeight > n.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(n).overflowY)) return n; n = n.parentElement; }
  return document.scrollingElement; })();
for (let i = 0; i < 20 && seen.size < LIMIT; i++) { grab(); sc.scrollTop = sc.scrollHeight; await new Promise(s => setTimeout(s, 900)); }
grab();
window.__xdur = [...seen.values()];
window.__xdur.length;   // 再分段输出：window.__xdur.slice(0, 30).join('\n')
