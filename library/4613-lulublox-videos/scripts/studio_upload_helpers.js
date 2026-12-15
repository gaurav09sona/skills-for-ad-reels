// YouTube Studio upload helpers (paste once into the Studio tab with javascript_tool; they live on `window`).
// Needs scripts/servidor_envio.py LOTE running (127.0.0.1:8868, or the port it prints: set window.__porta = N first). Works with the Portuguese and the English UI.
// Flow per video N (tested on 2026-10-16, 28 uploads):
//   1. await __iniciar2('NN')      -> opens Create > Upload, sends the file, fills title/description, kids radio
//      (from the agenda's feito_para_criancas), language English, Category Gaming when needed, focuses the game box.
//   2. type "Roblox" with real keys (computer.type), wait 2 s, find "Roblox 2006 game suggestion option", click it,
//      WAIT 1.5 s (the dropdown takes the focus back), then  await __focar('input[aria-label=Tags]').
//   3. type __meta.tags.join(', ') + ',' with real keys; poll the game box (it reads empty while "Saving...");
//      check __chips() === __meta.tags.length, then  await __passo3()  (Next x3, opens the date picker).
//   4. ctrl+a, type the date in the box's format ("Oct 31, 2026" / "31 de out. de 2026"), Return;
//      await __fusoHora('09:00' | '11:45' | '18:00' | '20:00')  -> check fuso GMT-0300, hora and the date in `resumo`.
//   5. await __programar()  -> {link, quando}; then  lote.py marcar LOTE N agendado --link LINK
//      (copy the link from THIS result, never type it from memory).
window.__criar = () => document.querySelector('ytcp-button#create-icon') || [...document.querySelectorAll('ytcp-button')].find(e => /^(criar|create)$/i.test((e.innerText || '').trim()) && e.offsetParent);
window.__passo1 = async (N) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const clicar = el => (el.querySelector('button') || el).click();
  for (const b of [...document.querySelectorAll('ytcp-button, button')].filter(b => /^(close|fechar)$/i.test((b.innerText || '').trim()) && b.offsetParent)) { clicar(b); await espera(500); }
  clicar(window.__criar()); await espera(1200);
  [...document.querySelectorAll('tp-yt-paper-item, ytcp-text-menu tp-yt-paper-item, [role=menuitem]')].find(i => /upload videos|enviar v.deos/i.test(i.innerText) && i.offsetParent).click(); await espera(2500);
  const m = await (await fetch('http://127.0.0.1:' + (window.__porta || 8868) + '/meta/' + N)).json();
  const blob = await (await fetch('http://127.0.0.1:' + (window.__porta || 8868) + '/video/' + N)).blob();
  const input = document.querySelector('ytcp-uploads-file-picker input[type=file][name=Filedata]');
  const dt = new DataTransfer(); dt.items.add(new File([blob], m.arquivo, {type: 'video/mp4'}));
  input.files = dt.files; input.dispatchEvent(new Event('change', {bubbles: true}));
  let t0 = Date.now(); while (!document.querySelector('ytcp-uploads-dialog #title-textarea #textbox') && Date.now() - t0 < 30000) await espera(500);
  await espera(6000);
  const d = document.querySelector('ytcp-uploads-dialog');
  const preencher = (sel, texto) => { const c = d.querySelector(sel); c.focus(); document.execCommand('selectAll', false, null); document.execCommand('insertText', false, texto); c.dispatchEvent(new Event('input', {bubbles: true})); return c.innerText; };
  const t = preencher('#title-textarea #textbox', m.titulo); await espera(500);
  const ds = preencher('#description-textarea #textbox', m.descricao); await espera(500);
  const mais = d.querySelector('#toggle-button'); if (mais) { clicar(mais); await espera(1500); }
  const marcados = [];
  const kids = m.feito_para_criancas === false ? 'VIDEO_MADE_FOR_KIDS_NOT_MFK' : 'VIDEO_MADE_FOR_KIDS_MFK';
  for (const nome of [kids, 'VIDEO_PAID_PRODUCT_PLACEMENT_NO', 'VIDEO_HAS_ALTERED_CONTENT_NO']) { const r = d.querySelector('[name=' + nome + ']'); if (r) { r.click(); await espera(400); marcados.push(nome + ':' + (r.checked || r.getAttribute('aria-checked'))); } else marcados.push(nome + ':MISSING'); }
  window.__meta = m;
  return {titulo: t === m.titulo, desc: ds.length, marcados, tags: m.tags.length, arquivo: m.arquivo};
};
window.__escolher = async (rotulo, opcao) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const d = document.querySelector('ytcp-uploads-dialog');
  const sel = [...d.querySelectorAll('ytcp-form-select')].find(x => x.offsetParent && rotulo.test((x.innerText || '').replace(/\s+/g, ' ')));
  if (!sel) return 'no select';
  const trig = sel.querySelector('ytcp-dropdown-trigger, #trigger'); trig.scrollIntoView({block: 'center'}); trig.click(); await espera(900);
  let op = null; for (let k = 0; k < 12 && !op; k++) { op = [...document.querySelectorAll('tp-yt-paper-item, [role=option]')].find(i => i.offsetParent && opcao.test((i.innerText || '').trim())); if (!op) await espera(400); }
  if (!op) return 'no option';
  op.scrollIntoView({block: 'center'}); op.click(); await espera(700);
  return (sel.innerText || '').replace(/\s+/g, ' ').trim();
};
window.__JOGO = 'input[aria-label="Game title (optional)"], input[aria-label="Título do jogo (opcional)"]';
window.__focar = async (sel) => { const espera = ms => new Promise(r => setTimeout(r, ms)); const e = document.querySelector('ytcp-uploads-dialog').querySelector(sel); if (!e) return 'missing'; e.scrollIntoView({block: 'center'}); await espera(500); e.click(); e.focus(); await espera(300); return document.activeElement === e; };
window.__iniciar = async (N) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  for (const b of [...document.querySelectorAll('ytcp-button, button')].filter(b => /^(fechar|close)$/i.test((b.innerText || '').trim()) && b.offsetParent)) { (b.querySelector('button') || b).click(); await espera(600); }
  const r1 = await window.__passo1(N);
  const lang = await window.__escolher(/Idioma do v.deo|Video language/i, /^(Ingl.s|English)$/i);
  const foco = await window.__focar(window.__JOGO);
  return {r1, lang, foco};
};
window.__iniciar2 = async (N) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const r = await window.__iniciar(N);
  const d = document.querySelector('ytcp-uploads-dialog');
  if (!d.querySelector(window.__JOGO)) { r.cat = await window.__escolher(/^(Entertainment|People & Blogs|Category.*|Categoria.*|Entretenimento|Pessoas e blogs)$/i, /^(Gaming|Jogos)$/i); await espera(1200); }
  r.foco = await window.__focar(window.__JOGO);
  return r;
};
window.__chips = () => [...document.querySelectorAll('ytcp-uploads-dialog ytcp-chip, ytcp-uploads-dialog ytcp-free-text-chip')].filter(c => c.offsetParent).length;
window.__jogoOk = async () => { let jogo = ''; for (let k = 0; k < 12 && jogo !== 'Roblox'; k++) { await new Promise(r => setTimeout(r, 700)); const e = document.querySelector('ytcp-uploads-dialog').querySelector(window.__JOGO); jogo = e ? e.value : ''; } return jogo; };
window.__passo3 = async () => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const d = document.querySelector('ytcp-uploads-dialog');
  for (let i = 0; i < 3; i++) { d.querySelector('#next-button').click(); await espera(1600); }
  const trig = () => d.querySelector('#datepicker-trigger');
  if (!(trig() && trig().offsetParent)) { const exp = d.querySelector('#second-container-expand-button'); if (exp) { exp.click(); await espera(1200); } }
  trig().click(); await espera(1200);
  const inp = [...document.querySelectorAll('ytcp-date-picker input, tp-yt-paper-input input, input')].find(i => i.offsetParent && /\d{4}/.test(i.value || ''));
  if (!inp) return 'no date input';
  inp.focus(); inp.select();
  return {valor: inp.value, foco: document.activeElement === inp};
};
window.__fusoHora = async (hora) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const d = document.querySelector('ytcp-uploads-dialog');
  const fusoBtn = [...d.querySelectorAll('ytcp-button, button')].find(b => /fuso hor.rio|time ?zone/i.test((b.innerText || '').trim()) && b.offsetParent);
  let fuso = 'no button';
  if (fusoBtn) {
    (fusoBtn.querySelector('button') || fusoBtn).click(); await espera(1200);
    const op = [...document.querySelectorAll('tp-yt-paper-item, [role=option], ytcp-ve, li')].find(i => i.offsetParent && /GMT-0?3:?00\)?\s*(Hor.rio local|Local time)/i.test((i.innerText || '').replace(/\s+/g, ' ')));
    if (op) { op.scrollIntoView({block: 'center'}); op.click(); await espera(900); fuso = op.innerText.replace(/\s+/g, ' ').trim(); }
    else { fuso = 'option not found: ' + [...document.querySelectorAll('tp-yt-paper-item, [role=option]')].filter(i => i.offsetParent).slice(0, 5).map(i => i.innerText.trim()).join(' | '); }
  }
  const horaInp = [...d.querySelectorAll('input')].find(i => i.offsetParent && /^\d{1,2}:\d{2}(\s?[AP]M)?$/i.test((i.value || '').trim()));
  if (!horaInp) return {fuso, erro: 'no time input'};
  horaInp.click(); horaInp.focus(); await espera(900);
  const [hh, mm] = hora.split(':').map(Number);
  const h12 = ((hh + 11) % 12) + 1, ap = hh < 12 ? 'AM' : 'PM';
  const padroes = [new RegExp('^0?' + hh + ':' + String(mm).padStart(2, '0') + '$'), new RegExp('^0?' + h12 + ':' + String(mm).padStart(2, '0') + '\\s?' + ap + '$', 'i')];
  const opH = [...document.querySelectorAll('tp-yt-paper-item, [role=option]')].find(i => i.offsetParent && padroes.some(p => p.test((i.innerText || '').trim())));
  if (opH) { opH.scrollIntoView({block: 'center'}); opH.click(); await espera(800); }
  const texto = (d.querySelector('#schedule-radio-button, ytcp-visibility-scheduler, #second-container') || d).innerText.replace(/\s+/g, ' ');
  return {fuso, hora: horaInp.value, achouHora: !!opH, resumo: texto.slice(0, 260)};
};
window.__programar = async () => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const d = document.querySelector('ytcp-uploads-dialog');
  const titulo = (window.__meta && window.__meta.titulo) || '';
  const btn = d.querySelector('#done-button');
  (btn.querySelector('button') || btn).click();
  for (let i = 0; i < 50; i++) {
    await espera(700);
    for (const b of [...document.querySelectorAll('ytcp-button, button')].filter(b => /^(ok|entendi|got it)$/i.test((b.innerText || '').trim()) && b.offsetParent)) { (b.querySelector('button') || b).click(); await espera(400); }
    const dlg = [...document.querySelectorAll('ytcp-video-share-dialog, ytcp-dialog, tp-yt-paper-dialog')].find(x => x.offsetParent && /V.deo programado|Video scheduled/i.test(x.innerText || ''));
    if (dlg) {
      const a = [...dlg.querySelectorAll('a')].find(x => /youtube\.com\/shorts\/|youtu\.be\//.test(x.href));
      return {link: a && a.href.replace(/\?.*$/, ''), quando: (dlg.innerText.match(/(?:em|on|for) (.*?\d{1,2}:\d{2}(?:\s?[AP]M)?)/i) || [])[1]};
    }
    // sometimes Studio shows "Processing video" instead of "Video scheduled" (2026-10-28): close it and read the
    // video id from its row in the content list
    const proc = [...document.querySelectorAll('ytcp-dialog, tp-yt-paper-dialog, ytcp-uploads-still-processing-dialog')].find(x => x.offsetParent && /Processando v.deo|Processing video/i.test(x.innerText || ''));
    if (proc) {
      const fechar = [...proc.querySelectorAll('ytcp-button, button')].find(b => /^(fechar|close)$/i.test((b.innerText || '').trim()));
      if (fechar) (fechar.querySelector('button') || fechar).click();
      await espera(2500);
      const row = [...document.querySelectorAll('ytcp-video-row')].find(r => (r.innerText || '').includes(titulo.slice(0, 40)));
      const a = row && [...row.querySelectorAll('a')].find(x => /\/video\/[\w-]{11}\//.test(x.href));
      const id = a && a.href.match(/\/video\/([\w-]{11})\//)[1];
      return {link: id ? 'https://youtube.com/shorts/' + id : null, quando: null, via: 'processing'};
    }
  }
  return {erro: 'dialog did not appear'};
};

// --- 2026-11-02: one video in ONE browser_batch, about 1 minute each (78 uploads).
//   await __abre('NN'); computer.type "Roblox"; wait 2; (await __meio())[1]; ctrl+a; type the date; Return; wait 1;
//   await __fim('3 de dez. de 2026', '11:45'). Tags go in by JS, nothing else needs real keys.
//   Why these exist: the "Vídeo programado" notice can stay open or come back late, and closing it while a new upload
//   dialog is open closes that dialog too: the video stays PRIVATE, with no date. Then find it with the channel search,
//   click it (the upload dialog reopens), __reabre('NN'), and continue from "Roblox". Studio can also answer with
//   "Processando vídeo ... ficará público em DATE": that counts as scheduled, and the link comes from the upload dialog.
window.__jogoClica = async () => { const espera = ms => new Promise(r => setTimeout(r, ms)); for (let k = 0; k < 12; k++) { const op = [...document.querySelectorAll('tp-yt-paper-item, [role=option], ytcp-text-menu tp-yt-paper-item')].find(i => i.offsetParent && /Roblox/i.test(i.innerText || '')); if (op) { op.scrollIntoView({block: 'nearest'}); op.click(); await espera(1500); return (op.innerText || '').replace(/\s+/g, ' ').slice(0, 40); } await espera(400); } return null; };
window.__tagsJS = async () => { const espera = ms => new Promise(r => setTimeout(r, ms)); const d = document.querySelector('ytcp-uploads-dialog'); const e = d.querySelector('input[aria-label=Tags]'); e.scrollIntoView({block: 'center'}); await espera(300); e.focus(); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(e, window.__meta.tags.join(', ') + ','); e.dispatchEvent(new Event('input', {bubbles: true})); await espera(500); e.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true})); await espera(800); return [window.__chips(), window.__meta.tags.length, e.value.length]; };
window.__meio = async () => { const j = await window.__jogoClica(); await window.__focar('input[aria-label=Tags]'); const t = await window.__tagsJS(); const jogo = await window.__jogoOk(); if (t[0] !== t[1]) throw new Error('chips ' + t); if (jogo !== 'Roblox') throw new Error('jogo ' + jogo); return [j, t, await window.__passo3()]; };
window.__confere = (dataTxt, hora) => { const r = window.__r; if (!r || !r.fuso.includes('GMT-0300')) throw new Error('fuso'); if (r.hora !== hora) throw new Error('hora ' + r.hora); if (!r.resumo.includes(dataTxt)) throw new Error('data ' + r.resumo.slice(0, 120)); return 'ok'; };
window.__linkDlg = () => { const d = document.querySelector('ytcp-uploads-dialog'); const a = d && [...d.querySelectorAll('a')].find(x => /youtube\.com\/shorts\/|youtu\.be\//.test(x.href)); return a ? a.href.replace(/\?.*$/, '') : null; };
window.__fechaShare = async () => { for (let k = 0; k < 10; k++) { const x = [...document.querySelectorAll('tp-yt-paper-dialog')].find(x => /V.deo programado|Video scheduled/i.test(x.innerText || '') && getComputedStyle(x).display !== 'none'); if (!x) return k; const b = [...x.querySelectorAll('ytcp-button, button')].find(b => /^(fechar|close)$/i.test((b.innerText || '').trim())); if (b) (b.querySelector('button') || b).click(); await new Promise(r => setTimeout(r, 700)); } return 'still open'; };
window.__fechaProc = async () => { for (let k = 0; k < 6; k++) { const x = [...document.querySelectorAll('tp-yt-paper-dialog')].find(x => /Processando v.deo|Processing video/i.test(x.innerText || '') && getComputedStyle(x).display !== 'none'); if (!x) return k; const b = [...x.querySelectorAll('ytcp-button, button')].find(b => /^(fechar|close)$/i.test((b.innerText || '').trim())); if (b) (b.querySelector('button') || b).click(); await new Promise(r => setTimeout(r, 800)); } };
window.__programar = async (txtData) => { const espera = ms => new Promise(r => setTimeout(r, ms)); const link = window.__linkDlg(); const d = document.querySelector('ytcp-uploads-dialog'); if (d) { const btn = d.querySelector('#done-button'); (btn.querySelector('button') || btn).click(); } const dia = txtData.split(' ')[0] + ' de '; for (let i = 0; i < 40; i++) { await espera(700); for (const b of [...document.querySelectorAll('ytcp-button, button')].filter(b => /^(ok|entendi|got it)$/i.test((b.innerText || '').trim()) && b.offsetParent)) { (b.querySelector('button') || b).click(); await espera(400); } const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(x => /V.deo programado|Video scheduled|Processando v.deo/i.test(x.innerText || '') && getComputedStyle(x).display !== 'none' && (x.innerText || '').includes('público em ' + dia)); if (dlg) { const m = dlg.innerText.match(/(?:em|on|for) (\d.*?\d{1,2}:\d{2})/i); return {link, quando: m && m[1]}; } } return {erro: 'dialog did not appear', link}; };
window.__limite = () => /limite diário|daily upload limit/i.test((document.querySelector('ytcp-uploads-dialog') || {}).innerText || ''); // 2026-11-06: after ~58 uploads in a day; check right after __abre
window.__fim = async (data, hora) => { for (let k = 0; k < 3; k++) { window.__r = await window.__fusoHora(hora); if (window.__r.hora === hora) break; await new Promise(x => setTimeout(x, 800)); } /* 2026-11-07: the time sometimes stayed 00:00 on the first try */ window.__confere(data, hora); const r = await window.__programar(data); if (!r.quando || !r.quando.endsWith(hora)) throw new Error('resultado ' + JSON.stringify(r)); r.fechou = [await window.__fechaShare(), await window.__fechaProc()]; await new Promise(x => setTimeout(x, 1200)); return r; };
window.__abre = async (N) => { const esp = ms => new Promise(r => setTimeout(r, ms)); await window.__fechaShare(); await esp(2500); await window.__fechaShare(); await esp(800); const r = await window.__iniciar2(N); if (r.r1.desc < 400) throw new Error('desc without the music credit: run metadados and restart servidor_envio'); let lang = r.lang; for (let k = 0; k < 3 && !/Ingl.s|English/.test(lang || ''); k++) { await esp(800); lang = await window.__escolher(/Idioma do v.deo|Video language/i, /^(Ingl.s|English)$/i); } if (!/Ingl.s|English/.test(lang || '')) throw new Error('idioma ' + lang); const f = await window.__focar(window.__JOGO); if (f !== true) throw new Error('foco ' + f); return [r.r1.desc, lang, r.r1.marcados.join(' ')]; }; // 2026-11-06: the language dropdown sometimes kept Portuguese (19 of 44 in January, 1 of 3 on 06/11): retried here
window.__reabre = async (n) => { const espera = ms => new Promise(r => setTimeout(r, ms)); window.__meta = await (await fetch('http://127.0.0.1:' + (window.__porta || 8868) + '/meta/' + n)).json(); const d = document.querySelector('ytcp-uploads-dialog'); const mais = d.querySelector('#toggle-button'); let g = await window.__focar(window.__JOGO); if (g === 'missing') { (mais.querySelector('button') || mais).click(); await espera(1500); g = await window.__focar(window.__JOGO); } return [g, window.__chips()]; };
// Whole-batch check without opening a page per video: audio language, game and description of a scheduled video.
window.__fichaVideo = async (id) => { const t = await (await fetch('/video/' + id + '/edit')).text(); return {id, lingua: (t.match(/"audioLanguage":\{"languageCode":"(\w+)"\},"allowRatings"/) || [])[1], jogo: (t.match(/"gameTitle":\{"title":"([^"]*)"/) || [])[1], mfk: (t.match(/"(?:madeForKids|isMadeForKids|effectiveMfk)"\s*:\s*"?(\w+)/) || [])[1], musica: /Music:/.test(t)}; };
'helpers ok'
