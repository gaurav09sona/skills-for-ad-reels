# Posting on YouTube (LuluBlox YT)

By default Lulu videos go to the **LuluBlox YT** channel (`UCuSjAXe84Yzfi8BqN5SBQdw`, see `config.json`). A batch can
name another channel in its `lote.json` (`"canal": {"nome", "handle", "id"}`), only when the user asks for it.
Example: the 2026-10-17 batch went to **Phonkfox** (`@PHONKFOXS`, `UCf-oNM_HXDYMXPw5Kn2n3gw`), on another Google
account whose Studio UI is in **English**. Before every upload, check the channel id in the Studio URL. The user is
already signed in to YouTube Studio in their Chrome (Claude in Chrome); never type passwords, never change account
or channel settings.

## Settings for every Lulu video (decided with the user on 2026-10-15)

| Field | Value |
|---|---|
| Schedule | **09:00, 11:45 and 20:00 of the same day** (owner, 2026-11-30; until then four a day with 18:00 too; the January 2027 batches kept their 18:00 slot after the move), time zone `(GMT-0300) Local time` (America/Sao_Paulo). `lote.py agenda` fills the slots. |
| Audience | Channel default (`config.json`): **not made for kids** (`VIDEO_MADE_FOR_KIDS_NOT_MFK`) since 2026-11-30 (owner). A batch can override it in `lote.json` / `roteiro.json` (`"feito_para_criancas": true`) and then uses `VIDEO_MADE_FOR_KIDS_MFK`; `lote.py metadados/agenda` carry the choice to `publicacao.json` and `agenda.json`. |
| Paid promotion | No (`VIDEO_PAID_PRODUCT_PLACEMENT_NO`) |
| Altered content | No (`VIDEO_HAS_ALTERED_CONTENT_NO`) |
| Video language | English |
| Category | Gaming, with the game title **Roblox** (pick the `Roblox` / `Roblox 2006` suggestion). Gaming + the Roblox game card got the most reach for Roblox Shorts. |
| Title / description / tags | from `publicacao.json` (`lote.py metadados`): English, SEO for kids' Roblox searches, `#shorts #roblox` in the title, tags ≤ 500 characters. |
| Thumbnail | the user makes it; leave the default. |

## How the upload is automated

The Studio UI of this account is in **Portuguese** (Criar, Enviar vídeos, Mostrar mais, Próxima, Programar,
Entendi, Horário local). The snippets below accept the Portuguese and English labels.

For a big batch, paste `scripts/studio_upload_helpers.js` once in the Studio tab and do each video in ONE
`browser_batch` (about 1 minute each): `await __abre('NN')`, type "Roblox", wait 2, `(await __meio())[1]`, ctrl+a,
type the date ("3 de dez. de 2026"), Return, wait 1, `await __fim(data, hora)`. Restart `servidor_envio.py` after
`metadados`: it loads the descriptions at start, and `__abre` refuses one without the music credit. At the end run
`__fichaVideo(id)` on every video: on 2026-11-02, 29 of 78 had saved language Portuguese even though the upload dialog
showed English, so fix those on the edit page ("Mostrar mais" → "Idioma do vídeo" → "Inglês" → Save).
Stay on the page until the fetched edit page reads `audioLanguage` `en`, polling every 3 s, or the change is lost. The daily upload
limit is about 100 videos: when Studio shows "O limite diário de envios foi alcançado", stop and resume 24 hours later.

1. `python scripts/servidor_envio.py LOTE` serves `GET /meta/NN` (title, description, tags, file name) and
   `GET /video/NN` (the final MP4) on 127.0.0.1:8868 only. If Windows reserved that port, the server takes the next free
   one and prints it: run `window.__porta = N` in the Studio tab first.
2. In the Studio tab (channel content page), run with `javascript_tool`:

```js
const espera = ms => new Promise(r => setTimeout(r, ms)); const N = '01';
const clicar = el => (el.querySelector('button') || el).click();
for (const b of [...document.querySelectorAll('ytcp-button, button')].filter(b => /^(close|fechar)$/i.test((b.innerText || '').trim()) && b.offsetParent)) { clicar(b); await espera(500); }
// the Create button lost its id in Oct 2026: find it by its label
clicar(document.querySelector('ytcp-button#create-icon') || [...document.querySelectorAll('ytcp-button')].find(e => /^(criar|create)$/i.test((e.innerText || '').trim()) && e.offsetParent)); await espera(1200);
[...document.querySelectorAll('tp-yt-paper-item')].find(i => /upload videos|enviar v.deos/i.test(i.innerText) && i.offsetParent).click(); await espera(2500);
const m = await (await fetch('http://127.0.0.1:' + (window.__porta || 8868) + '/meta/' + N)).json();
const blob = await (await fetch('http://127.0.0.1:' + (window.__porta || 8868) + '/video/' + N)).blob();
const input = document.querySelector('ytcp-uploads-file-picker input[type=file][name=Filedata]');
const dt = new DataTransfer(); dt.items.add(new File([blob], m.arquivo, {type: 'video/mp4'}));
input.files = dt.files; input.dispatchEvent(new Event('change', {bubbles: true}));
let t0 = Date.now(); while (!document.querySelector('ytcp-uploads-dialog #title-textarea #textbox') && Date.now() - t0 < 30000) await espera(500);
await espera(6000);
const d = document.querySelector('ytcp-uploads-dialog');
const preencher = (sel, texto) => { const c = d.querySelector(sel); c.focus(); document.execCommand('selectAll', false, null); document.execCommand('insertText', false, texto); c.dispatchEvent(new Event('input', {bubbles: true})); return c.innerText; };
preencher('#title-textarea #textbox', m.titulo); await espera(500);
preencher('#description-textarea #textbox', m.descricao); await espera(500);
const mais = d.querySelector('#toggle-button'); if (mais) { clicar(mais); await espera(1500); }
for (const nome of [m.feito_para_criancas === false ? 'VIDEO_MADE_FOR_KIDS_NOT_MFK' : 'VIDEO_MADE_FOR_KIDS_MFK', 'VIDEO_PAID_PRODUCT_PLACEMENT_NO', 'VIDEO_HAS_ALTERED_CONTENT_NO']) { const r = d.querySelector('[name=' + nome + ']'); if (r) { r.click(); await espera(400); } }
```

3. Language: a dropdown helper (`ytcp-form-select` whose text matches the label), then pick `Inglês`/`English`:

```js
window.__escolher = async (rotulo, opcao) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const d = document.querySelector('ytcp-uploads-dialog');
  const sel = [...d.querySelectorAll('ytcp-form-select')].find(x => x.offsetParent && rotulo.test((x.innerText || '').replace(/\s+/g, ' ')));
  const trig = sel.querySelector('ytcp-dropdown-trigger, #trigger'); trig.scrollIntoView({block: 'center'}); trig.click(); await espera(900);
  const op = [...document.querySelectorAll('tp-yt-paper-item, [role=option]')].find(i => i.offsetParent && opcao.test((i.innerText || '').trim()));
  op.scrollIntoView({block: 'center'}); op.click(); await espera(700);
  return (sel.innerText || '').replace(/\s+/g, ' ').trim();
};
await window.__escolher(/Idioma do v.deo|Video language/i, /^(Ingl.s|English)$/i);
```

   The language list renders a moment after it opens: wait for the `Inglês` option (retry ~5 s) before clicking.
   **Check the saved language afterwards** (2026-10-28): in 4 of 14 uploads the dialog showed `Inglês` but the video
   was saved as `Português`. After scheduling the batch, open `studio.youtube.com/video/ID/edit`, click *Mostrar mais*
   and read `Idioma do vídeo`; fix the wrong ones with real clicks (dropdown, then the `Inglês` option) and *Salvar*.
   Inside the upload dialog the field is not reliable either way: after switching steps it may show `Português`
   for a video that is saved in English. Only the edit page tells the truth.

4. Category stays **Jogos/Gaming** (the account default). Focus the game title box from JS (`scrollIntoView`,
   `click()`, `focus()`; a coordinate click can land on another field after the dialog scrolls), or click the game title box (`input[aria-label="Título do jogo
   (opcional)"]`), type `Roblox` with real key presses (`computer` → `type`) and click the `Roblox 2006` suggestion.
5. Tags: click `input[aria-label=Tags]`, type `m.tags.join(', ') + ','` with real key presses and check that the
   number of chips (`ytcp-chip, ytcp-free-text-chip`) equals the number of tags.
6. Next ×3 (`#next-button`), open scheduling (`#second-container-expand-button`), open the date picker
   (`#datepicker-trigger`), select the date input and type the date in the UI format (`17 de out. de 2026`) + Enter.
   Time zone button → `(GMT-0300) Horário local`. Click the time input and pick the exact option. The list has 96 options, every 15 minutes: another minute (11:40) is not in it, and a typed time can be saved as 00:00.
   Before `#done-button` (**Programar**), check the date, the time and `GMT-0300` in the dialog.
7. Close the "Entendi/Got it" notice; the share dialog shows "Vídeo programado … DATE às HH:MM" and the Shorts
   link. Save it with `python scripts/lote.py marcar LOTE N agendado --link URL`.

English UI / new account (Phonkfox, 2026-10-16) — differences that cost retries:
- The account default category was **Entertainment**, so the game title box did not exist. Switch Category to
  Gaming first: `__escolher(/^(Entertainment|People & Blogs|Category.*)$/i, /^Gaming$/i)`. Then the
  `input[aria-label="Game title (optional)"]` appears.
- After clicking the `Roblox 2006` option, wait about 1.5 s **before** focusing Tags. The dropdown puts the focus
  back on the game box, and the typed tags otherwise end up in the game title. While the dialog says
  "Saving…", the game box can read empty for a moment: poll it before deciding.
- The date box uses `Oct 17, 2026` (select all, type, Enter). The time options are `9:00 AM` / `6:00 PM`, and the
  time zone option is `(GMT-0300) Local Time`. The scheduled dialog says "Video scheduled … October 17, 2026 at
  9:00 AM".
- A "Help us improve policy checks" card shows up at the bottom right. Leave it alone (it is a survey).

Uploads in a row: YouTube may limit the daily uploads of a new channel. If the dialog shows a limit, stop and tell
the user which videos are left; never try another channel.

Checks that saved time in the 2026-10-23 batch: verify `chips === tags.length` and the title before Next; verify the
date text, `HH:MM` and `GMT-0300` in one call and only then click Programar; read the link from the dialog that says
"Vídeo programado" (the upload dialog also shows a link before scheduling). In the content list, a not-made-for-kids
Short shows comments on; a made-for-kids one shows "Comentários desativados".

## Changing videos that are already scheduled (2026-11-30)

**Audience in bulk.** Content → Shorts, filter "Conteúdo para crianças" → "Conteúdo para crianças (definido por você)",
sorted by date. Select the page (or only the scheduled rows: click each row's `ytcp-checkbox-lit` and check the
"N selecionados" text), Editar → Público → "Não é conteúdo para crianças" → Atualizar vídeos → tick "Entendo as
consequências" → Atualizar vídeos. It runs in the background ("Atualizando vídeos"); wait ~20 s, reload, and the
filter count drops by the number changed. One bulk update at a time.

**Date and time, one video at a time, from a single script.**
- The edit page HTML no longer carries the video data (`scheduledTimeSeconds` and `audioLanguage` are gone from
  `fetch('/video/ID/edit')`), so `__fichaVideo` reads nothing now. Read the time in the visibility dialog instead.
- Within a day, the content list sorted by date (descending) lists the videos by time, latest first.
- Navigate inside the Studio app so `window` survives: create `<a href="/video/ID/edit">`, click it, wait for
  `#textbox` to show the title. After a few of these the page keeps hidden copies of old dialogs, so pick only
  visible elements (`[...document.querySelectorAll(s)].find(x => x.offsetParent)`).
- Visibility: `ytcp-video-metadata-visibility #select-button` → `ytcp-video-visibility-select ytcp-datetime-picker`
  (`#datepicker-trigger` text such as "3 de jan. de 2027", time in `#textbox input`). Check both before changing.
- Date: typing into the date box needs real key presses, and a synthetic Enter is ignored. A script can click the
  calendar instead: open `#datepicker-trigger`, use `#next-month` / `#prev-month` until a `.calendar-month` with the
  label "JAN. DE 2027" is visible, then click its `.calendar-day` with the day number.
- Time: click the time input and click the `tp-yt-paper-item` with the exact text ("11:45"). The time zone stays
  "(GMT-0300) Horário local".
- Concluir (`ytcp-button#save-button`), Salvar (`ytcp-button#save`), wait until Salvar is disabled again, reopen the
  dialog and read date and time back. Stop at the first mismatch.
- Wait for each element instead of fixed sleeps: the dialog sometimes takes a few seconds to reopen and the time list
  to appear (both stopped the first runs). A run that stops before Concluir saved nothing: reload the page (hidden
  dialogs pile up) and resume from that video.
- Leave holiday videos (Christmas, New Year, Valentine's Day) on their days, and check the titles before moving:
  "I could not reach the top of the tree" was a Christmas-tree video without the word Christmas.
