// reel.js - motion engine for 9:16 Reels (default 1080x1920).
// Every time in a block comes from window.WORDS: word timings from a voice take (words.py) or from a beat sheet (beats.py).
// The picture is a pure function of t, so any frame can be rendered on its own (render.py captures each frame on a fresh page).
// Rules: words fade in and never move; the camera holds still and only slides between shots; photos may push in slowly;
// drawings draw on as they are named; no bounce, overshoot, elastic or spring easing anywhere.
window.FONTS=["500 80px 'Cormorant Garamond'","italic 500 80px 'Cormorant Garamond'","600 80px 'Cormorant Garamond'","300 30px 'Jost'","400 30px 'Jost'","500 30px 'Jost'",
  "500 80px 'Noto Naskh Arabic'","600 80px 'Noto Naskh Arabic'","300 30px 'IBM Plex Sans Arabic'","400 30px 'IBM Plex Sans Arabic'","500 30px 'IBM Plex Sans Arabic'"];
const $=id=>document.getElementById(id);
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=x=>1-Math.pow(1-clamp(x),3), eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};

// Motion tokens: every duration in the engine comes from here. Change a timing here, never as a literal in a block.
const MOTION=Object.freeze({
  WORD_FADE:0.28,   // a word fades in over this, then stays still
  WORD_LEAD:0.08,   // a word starts fading this much before it is spoken
  STREAM:0.10,      // headline words in stream mode: one word every 0.1 s, left to right
  REVEAL:0.5,       // fade-in of a block, chip, swatch or label
  EXIT:0.4,         // fade-out
  FILL_AFTER:0.2,   // fill of a drawn shape fades in after its stroke
  POP_FROM:0.86,    // 'pop' starts at 86 % size (scales about its own centre)
  DRAW_STAGGER:0.55, DRAW_PART:0.45,  // draw-on: parts of one element start staggered across 55 % of its time
  CAM_SLIDE:0.8,    // camera slide between shots
  CAM_LEAD:0.35,    // the slide starts this much before the shot's cue
  PUSH_MAX:0.06,    // slow push on a photo: at most +6 % over its hold, constant speed
  WIPE:1.2,         // before/after wipe
  BLOCK_IN:0.25, BLOCK_OUT:0.3});

// norm: lower case, Arabic-Indic and Persian digits -> 0-9, Arabic diacritics (tashkeel) and tatweel removed, alef/yaa/taa
// marbuta forms folded (as speech recognisers spell them inconsistently), then every character that is not a letter or
// digit in any script is dropped. A word that normalises to '' (punctuation only) never matches anything.
const norm=s=>String(s).normalize('NFKC').toLowerCase()
  .replace(/[\u0660-\u0669]/g,d=>String(d.charCodeAt(0)-0x660)).replace(/[\u06F0-\u06F9]/g,d=>String(d.charCodeAt(0)-0x6F0))
  .replace(/[\u064B-\u065F\u0670\u0640]/g,'').replace(/[\u0622\u0623\u0625\u0671]/g,'\u0627').replace(/\u0649/g,'\u064A').replace(/\u0629/g,'\u0647')
  .replace(/[^\p{L}\p{N}]/gu,'');
let WORDS=[], END=0; const LEAD=0.5; let TAIL=0.9;
const FW=(window.FRAME&&window.FRAME.w)||1080, FH=(window.FRAME&&window.FRAME.h)||1920, PORTRAIT=FH>FW;
// Safe zone: text, captions and labels stay inside this box (the app's own buttons and caption cover the rest).
// Default = top 14 %, bottom 35 %, sides 6 % of the frame (third-party Reels guidance; re-measure from a phone screenshot).
let SAFE=PORTRAIT?{x0:Math.round(FW*0.06),y0:Math.round(FH*0.14),x1:Math.round(FW*0.94),y1:Math.round(FH*0.65)}:{x0:0,y0:0,x1:FW,y1:FH};
function safeZone(z){ SAFE=Object.assign({},SAFE,z); }
// rel('photos/a.jpg') = a file next to the block script (use it for every photo, swatch and clip path)
const rel=p=>new URL(p,window.BLOCKSRC).href;
const css=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim();

// any integer 0-9999 matches its spoken form, so a cue "12" finds "twelve" in a voice take
const NUM_ONES=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen'];
const NUM_TENS=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety'];
function numWord(s){ if(!/^\d{1,4}$/.test(s)) return null; let n=+s; if(String(n)!==s) return null; let w='';
  if(n>=1000){ w+=NUM_ONES[Math.floor(n/1000)]+'thousand'; n%=1000; }
  if(n>=100){ w+=NUM_ONES[Math.floor(n/100)]+'hundred'; n%=100; }
  if(n>=20){ w+=NUM_TENS[Math.floor(n/10)]; n%=10; if(n) w+=NUM_ONES[n]; } else if(n||!w) w+=NUM_ONES[n];
  return w; }
function eq(a,b){ a=norm(a); b=norm(b); if(!a||!b) return false; return a===b || numWord(a)===b || numWord(b)===a; }  // number words: English only

// cue('phrase', after) = start time of the first match of the phrase at or after 'after'; throws if not found
function cue(phrase,after=0){ const tk=phrase.split(/\s+/).filter(x=>norm(x)); if(!tk.length) throw new Error('cue has no letters or digits: "'+phrase+'"');
  for(let i=0;i<WORDS.length;i++){ if(WORDS[i].s<after-0.05) continue; let ok=true;
    for(let k=0;k<tk.length;k++){ if(!WORDS[i+k]||!eq(WORDS[i+k].w,tk[k])){ok=false;break;} }
    if(ok) return WORDS[i].s; }
  throw new Error('cue not found: "'+phrase+'" after '+after); }
function cueEnd(phrase,after=0){ const t=cue(phrase,after); const tk=phrase.split(/\s+/).filter(x=>norm(x));
  const i=WORDS.findIndex(w=>w.s===t); return WORDS[i+tk.length-1].e; }

// headline: *accent italic* words, ~unspoken words. Default: each word fades in on its own spoken word.
// opts.stream=true: words fade in left to right every MOTION.STREAM from 'after' (use when the headline paraphrases the voice).
const HL=[];
function hl(el,text,after,opts={}){ if(typeof el==='string') el=$(el);
  const toks=text.split(/\s+/).filter(Boolean); let t=after, wi=WORDS.findIndex(w=>w.s>=after-0.05); if(wi<0) wi=WORDS.length;
  const ws=[]; let h=''; let inAcc=false;
  toks.forEach((raw,i)=>{ let uns=false; if(raw.startsWith('~')){uns=true; raw=raw.slice(1);}
    let disp=raw, acc=inAcc; if(disp.startsWith('*')){ acc=true; inAcc=true; disp=disp.slice(1); } if(/\*[.,?:;!\u060C\u061B\u061F\u06D4]*$/.test(disp)){ disp=disp.replace(/\*([.,?:;!\u060C\u061B\u061F\u06D4]*)$/,'$1'); inAcc=false; }
    let ti=null;
    if(opts.stream) ti=after+i*MOTION.STREAM;
    else if(!uns){ const n=norm(disp); for(let j=wi;j<Math.min(WORDS.length,wi+8);j++){ if(eq(WORDS[j].w,n)){ ti=WORDS[j].s; wi=j+1; break; } } }
    if(ti===null) ti=t+0.12; t=ti; ws.push(ti);
    h+=`<span class="w"><span${acc?' class="it"':''}>${disp}</span></span> `; });
  el.innerHTML=h; HL.push({spans:[...el.querySelectorAll('.w>span')],ws}); return ws; }
function hlRender(t){ for(const {spans,ws} of HL) spans.forEach((s,i)=>{ s.style.opacity=eo((t-ws[i]+MOTION.WORD_LEAD)/MOTION.WORD_FADE).toFixed(3); }); }

// at(el, a, b, fx, dur): el appears at a and (optionally) leaves at b. fx: 'fade' | 'pop' | 'wipe' | 'draw'
const REV=[];
function at(el,a,b=null,fx='fade',dur=MOTION.REVEAL){ if(typeof el==='string') el=document.querySelector(el); REV.push({el,a,b,fx,dur}); return el; }
function revRender(t){ for(const r of REV){ const p=eo((t-r.a)/r.dur), q=r.b==null?0:eo((t-r.b)/MOTION.EXIT); const el=r.el;
  if(r.fx==='draw'){ drawProg(el,clamp((t-r.a)/r.dur)); el.style.opacity=(1-q).toFixed(3); continue; }
  el.style.opacity=(p*(1-q)).toFixed(3);
  if(r.fx==='pop' && el instanceof SVGElement){
    if(el._t0===undefined){ el._t0=el.getAttribute('transform')||''; const b=el.getBBox(); el._c=[b.x+b.width/2,b.y+b.height/2]; }
    const k=(MOTION.POP_FROM+(1-MOTION.POP_FROM)*p).toFixed(3), [cx,cy]=el._c; el.setAttribute('transform',`${el._t0} translate(${cx},${cy}) scale(${k}) translate(${-cx},${-cy})`); }
  else if(r.fx==='wipe') el.style.clipPath=`inset(0 ${((1-p)*100).toFixed(1)}% 0 0)`; } }

// draw-on: strokes draw in document order; dashed strokes keep their dash; filled rects grow along their long side;
// other fills and text fade in as their turn comes. A bare dashed element as an at() target: wrap it in a <g>.
const GEO='line,path,polyline,polygon,rect,circle,ellipse,text';
function drawParts(el){ if(el._parts) return el._parts; const L=el.matches&&el.matches(GEO)?[el]:[...el.querySelectorAll(GEO)];
  el._parts=L.filter(n=>!n.closest('defs,pattern,clipPath,mask,filter')).map(n=>{ const tag=n.tagName.toLowerCase(), cs=getComputedStyle(n);
    const stroke=cs.stroke!=='none'&&parseFloat(cs.strokeWidth)>0, fill=cs.fill!=='none'&&cs.fill!=='rgba(0, 0, 0, 0)';
    let kind='fade'; if(tag==='text') kind='text'; else if(tag==='rect'&&fill&&!stroke) kind='grow'; else if(stroke) kind='stroke';
    const P={n,kind,fo:+(n.getAttribute('fill-opacity')||1)};
    if(kind==='stroke'){ P.len=n.getTotalLength?n.getTotalLength():0; const da=n.getAttribute('stroke-dasharray'); P.dash=(da&&da!=='1'&&n.getAttribute('pathLength')!=='1')?da.split(/[ ,]+/).map(Number):null; if(!P.dash) n.removeAttribute('pathLength'); }
    if(kind==='grow'){ P.w=+n.getAttribute('width'); P.h=+n.getAttribute('height'); P.vert=P.h>P.w; }
    return P; }); return el._parts; }
function drawProg(el,p){ const parts=drawParts(el), n=parts.length; parts.forEach((P,i)=>{ const a=n>1?i/n*MOTION.DRAW_STAGGER:0, b=n>1?a+MOTION.DRAW_PART:1; const u=eio((p-a)/(b-a)), x=P.n;
  if(P.kind==='stroke'){ const L=P.len||1;
    if(P.dash){ const per=P.dash.reduce((s,v)=>s+v,0), shown=u*L; const arr=[]; let acc=0; while(acc<shown){ for(const v of P.dash){ arr.push(v); acc+=v; } } arr.push(L+per); x.setAttribute('stroke-dasharray',arr.join(' ')); x.setAttribute('stroke-dashoffset',0);
      x.style.opacity=(u>0&&shown>0)?1:0; }
    else { x.setAttribute('stroke-dasharray',`${L} ${L}`); x.setAttribute('stroke-dashoffset',((1-u)*L).toFixed(2)); x.style.opacity=u>0?1:0; }
    if(x.getAttribute('fill')&&x.getAttribute('fill')!=='none') x.style.fillOpacity=(P.fo*eo((p-b)/MOTION.FILL_AFTER)).toFixed(3); }
  else if(P.kind==='grow'){ if(P.vert) x.setAttribute('height',(P.h*u).toFixed(2)); else x.setAttribute('width',(P.w*u).toFixed(2)); x.style.opacity=u>0?1:0; }
  else x.style.opacity=u.toFixed(3); }); }

// camera: SHOTS = [[time, cx, cy, zoom], ...]. Holds dead still on each shot; slides (MOTION.CAM_SLIDE) between them.
// In portrait, stack shots vertically in the world (shot 2 at y 1920 + 960, ...) and slide down.
let SHOTS=[[0,FW/2,FH/2,1]]; let CAM_MOVING=false;
function cam(t){ let i=0; while(i<SHOTS.length-1 && t>=SHOTS[i+1][0]-MOTION.CAM_LEAD) i++;
  const s=SHOTS[i]; CAM_MOVING=false;
  if(i>0){ const pv=SHOTS[i-1]; const u=clamp((t-(s[0]-MOTION.CAM_LEAD))/MOTION.CAM_SLIDE); if(u<1){ CAM_MOVING=true; const e=eio(u);
      const z=Math.exp(Math.log(pv[3])+(Math.log(s[3])-Math.log(pv[3]))*e); return [pv[1]+(s[1]-pv[1])*e,pv[2]+(s[2]-pv[2])*e,z]; } }
  return [s[1],s[2],s[3]]; }

// ---- interior layers ----------------------------------------------------------------------------------------------
// photo({src, x, y, w, h, a, b, push:[from,to], focus:[fx,fy], bg, parent}): an image in a box (object-fit cover).
// push = scale at a and at b (constant speed, at most 1 + MOTION.PUSH_MAX). bg:true = a full-bleed background
// (text may sit on it; the overlap check ignores it). Put a scrim() under text that sits on a photo.
const PHOTOS=[];
function photo(o){ const d=document.createElement('div'); d.className='abs photo'+(o.bg?' bg':''); Object.assign(d.style,{left:o.x+'px',top:o.y+'px',width:o.w+'px',height:o.h+'px',overflow:'hidden'});
  const img=document.createElement('img'); img.src=o.src; img.style.cssText=`position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${(o.focus||[.5,.5]).map(v=>v*100+'%').join(' ')};transform-origin:${(o.focus||[.5,.5]).map(v=>v*100+'%').join(' ')}`;
  d.appendChild(img); (o.parent||$('world')).appendChild(d); o.d=d; o.img=img;
  const p=o.push||[1,1]; if(Math.max(...p)>1+MOTION.PUSH_MAX+1e-9) throw new Error('photo push above MOTION.PUSH_MAX: '+o.src);
  if(o.a!=null) at(d,o.a,o.b??null); PHOTOS.push(o); return d; }
function photoRender(t){ for(const o of PHOTOS){ const p=o.push||[1,1]; if(p[0]===p[1]) { o.img.style.transform=`scale(${p[0]})`; continue; }
  const a=o.a??0, b=o.b??END+TAIL; const u=clamp((t-a)/(b-a)); o.img.style.transform=`scale(${(p[0]+(p[1]-p[0])*u).toFixed(5)})`; } }

// beforeAfter({before, after, x, y, w, h, a, b, t, labels:['Before','After']}): 'before' shows from a; at t a vertical
// line wipes left to right (MOTION.WIPE) and uncovers 'after'. Everything sits in one container, so the overlap check
// treats it as one element. Labels sit inside the box, top-left / top-right.
const BA=[];
function beforeAfter(o){ const c=document.createElement('div'); c.className='abs ba'; Object.assign(c.style,{left:o.x+'px',top:o.y+'px',width:o.w+'px',height:o.h+'px',overflow:'hidden'});
  (o.parent||$('world')).appendChild(c); o.c=c; at(c,o.a,o.b??null);
  const box={x:0,y:0,w:o.w,h:o.h,parent:c};
  o.B=photo(Object.assign({src:o.before},box)); o.A=photo(Object.assign({src:o.after,push:o.push,a:o.t,b:o.b},box)); o.A.style.opacity=1;
  REV.pop(); // 'after' is revealed by the wipe, not by a fade
  const ln=document.createElement('div'); ln.className='abs ba-line'; Object.assign(ln.style,{left:'0px',top:'0px',height:o.h+'px'}); c.appendChild(ln); o.ln=ln;
  const L=o.labels||['Before','After']; o.l1=chip(L[0],28,28,c,true); o.l2=chip(L[1],o.w-28,28,c,true,'right');
  at(o.l1,o.a,o.t+MOTION.WIPE*0.5); at(o.l2,o.t+MOTION.WIPE,null); BA.push(o); return o; }
function baRender(t){ for(const o of BA){ const u=eio((t-o.t)/MOTION.WIPE); o.A.style.clipPath=`inset(0 ${((1-u)*100).toFixed(2)}% 0 0)`;
  o.ln.style.left=(u*o.w-1.5).toFixed(1)+'px'; o.ln.style.opacity=(u>0&&u<1)?1:0; } }

// chip(text, x, y, parent, onPhoto, align): a small uppercase label (starts hidden; show it with at()).
// align 'right' puts its right edge at x. swatch({...}): a material / colour sample with its name.
function chip(text,x,y,parent,onPhoto=false,align='left'){ const d=document.createElement('div'); d.className='abs chip'+(onPhoto?' on-photo':''); d.textContent=text;
  d.style.top=y+'px'; d.style.left=x+'px'; if(align==='right') d.style.transform='translateX(-100%)';
  d.style.opacity=0; (parent||$('world')).appendChild(d); return d; }
function swatch(o){ const d=document.createElement('div'); d.className='abs swatch'; Object.assign(d.style,{left:o.x+'px',top:o.y+'px',width:(o.size||200)+'px'});
  d.innerHTML=`<div class="chipcol" style="height:${o.size||200}px;background:${o.color||'transparent'};${o.src?`background-image:url('${o.src}');background-size:cover;`:''}"></div><div class="name">${o.name}</div>`+(o.note?`<div class="note">${o.note}</div>`:'');
  d.style.opacity=0; (o.parent||$('world')).appendChild(d); if(o.a!=null) at(d,o.a,o.b??null); return d; }
// scrim(x, y, w, h): a soft paper-coloured panel that keeps text readable on a photo
function scrim(x,y,w,h,parent){ const d=document.createElement('div'); d.className='abs scrim'; Object.assign(d.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px'}); d.style.opacity=0; (parent||$('world')).appendChild(d); return d; }

// clip({id, dir, n, fps, x, y, w, h, t0}): a video clip as a JPEG frame sequence made by frames.py (frame k = dir/f0000k.jpg)
const CLIPS=[];
function clip(o){ o.fps=o.fps||30; const d=document.createElement('div'); d.className='abs photo'+(o.bg?' bg':''); Object.assign(d.style,{left:o.x+'px',top:o.y+'px',width:o.w+'px',height:o.h+'px',overflow:'hidden'});
  const img=document.createElement('img'); img.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:cover'; d.appendChild(img); (o.parent||$('world')).appendChild(d);
  o.d=d; o.img=img; o.t0=o.t0||0; CLIPS.push(o); if(o.a!=null) at(d,o.a,o.b??null); return d; }
function clipRender(t){ for(const o of CLIPS){ const k=Math.min(o.n,Math.max(1,Math.floor((t-o.t0)*o.fps)+1)); if(o.img.dataset.k!==String(k)){ o.img.dataset.k=String(k); o.img.src=`${o.dir}/f${String(k).padStart(5,'0')}.jpg`; } } }

// ---- captions (burned in from WORDS; the current word in the accent colour) ----------------------------------------
// sentence and clause punctuation in Latin and Arabic script (، ؛ ؟ and the Arabic full stop ۔) ends a caption group
const PUNCT_END=/[.,;:?!\u060C\u061B\u061F\u06D4]+$/;
const CAP={on:false,n:3,top:0,el:null};
function captions(top,n=3){ CAP.on=true; CAP.n=n; CAP.top=top; const d=document.createElement('div'); d.id='cap'; d.className='cap'; d.style.top=top+'px';
  d.style.left=SAFE.x0+'px'; d.style.width=(SAFE.x1-SAFE.x0)+'px'; $('hud').appendChild(d); CAP.el=d;
  const G=[]; let g=[]; for(const w of WORDS){ g.push(w); if(g.length>=n||PUNCT_END.test(w.w)){ G.push(g); g=[]; } } if(g.length) G.push(g); CAP.G=G; }
function capRender(t){ if(!CAP.on) return; const G=CAP.G; let gi=-1; for(let i=0;i<G.length;i++){ if(t>=G[i][0].s-MOTION.WORD_LEAD) gi=i; }
  if(gi<0){ CAP.el.style.opacity=0; return; } const g=G[gi], last=g[g.length-1], nx=G[gi+1];
  const out=nx?Math.min(nx[0].s-MOTION.WORD_LEAD, last.e+0.6):last.e+0.6;
  if(t>out){ CAP.el.style.opacity=0; return; }
  const k=String(gi); if(CAP.el.dataset.k!==k){ CAP.el.dataset.k=k; CAP.el.innerHTML=g.map((w,i)=>`<span data-i="${i}">${w.w.replace(PUNCT_END,'').replace(/</g,'&lt;')}</span>`).join(' '); }
  const acc=css('--accent'), ink=css('--ink');
  [...CAP.el.children].forEach((sp,i)=>{ sp.style.color=(t>=g[i].s&&t<g[i].e+0.05)||(i===g.length-1&&t>=g[i].s)?acc:ink; });
  CAP.el.style.opacity=Math.min(eo((t-g[0].s+MOTION.WORD_LEAD)/MOTION.WORD_FADE),1).toFixed(3); }

// rtl(): Arabic (or any right-to-left) reel. Sets dir=rtl, lang=ar and the Arabic fonts. Headlines and captions then lay out
// right to left; hl() still fades words in reading order (first word = rightmost). Call it first in boot().
// Place text boxes with left + width as usual; the text aligns to the right edge of its box.
function rtl(lang='ar'){ const r=document.documentElement; r.dir='rtl'; r.lang=lang; document.body.classList.add('rtl'); }

// ---- frame ----------------------------------------------------------------------------------------------------------
const TICK=[];   // extra per-frame functions f(t) a block may add
function handle(text){ $('handle').textContent=text; }
function render(vt){ const t=vt-LEAD; const [cx,cy,z]=cam(t);
  $('world').style.transform=`translate(${(FW/2-cx*z).toFixed(2)}px,${(FH/2-cy*z).toFixed(2)}px) scale(${z.toFixed(4)})`;
  hlRender(t); revRender(t); photoRender(t); baRender(t); clipRender(t); capRender(t); for(const f of TICK) f(t);
  $('handle').style.opacity=eo((t+0.2)/MOTION.REVEAL).toFixed(3);
  document.body.style.opacity=Math.min(clamp(vt/MOTION.BLOCK_IN),1-clamp((t-(END+TAIL-MOTION.BLOCK_OUT))/MOTION.BLOCK_OUT)).toFixed(3); }
function setup(){ return +(LEAD+END+TAIL).toFixed(3); }
function boot(build){ WORDS=window.WORDS; END=window.END; build(); window.render=render; window.setup=setup; }

// arrow(x1,y1,x2,y2,colour,width): an SVG line with an open head, for plans and callouts
function arrow(x1,y1,x2,y2,col='currentColor',w=3){ const a=Math.atan2(y2-y1,x2-x1), L=18;
  const p1=[x2-L*Math.cos(a-0.45),y2-L*Math.sin(a-0.45)], p2=[x2-L*Math.cos(a+0.45),y2-L*Math.sin(a+0.45)];
  return `<g><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="${w}"/><polyline points="${p1.join(',')} ${x2},${y2} ${p2.join(',')}" fill="none" stroke="${col}" stroke-width="${w}"/></g>`; }

// ---- check: overlaps + safe zone (render.py ... check) ----------------------------------------------------------------
// Fails on any overlap between separate elements (text, drawings, chips, swatches, photos, captions) and on any text
// outside SAFE while the camera holds. Strokes are tested along their drawn length. Elements of class 'bg' (full-bleed
// photos) and children marked data-nov are ignored. A label inside its own box (rect/circle) is allowed.
function _vis(n){ let o=1; for(let e=n;e&&e!==document.body;e=e.parentElement){ const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') return 0; o*=+cs.opacity; } return o; }
function _ownerOf(n){ if(n._owner) return n._owner; for(let e=n;e;e=e.parentElement){ if(e._owner) return e._owner; if(e.parentElement&&(e.parentElement.id==='world'||e.parentElement.id==='hud')) return e; } return null; }
function _name(e){ if(!e) return '?'; if(e.id) return '#'+e.id; const tx=(e.textContent||'').trim().replace(/\s+/g,' ').slice(0,28); return (e.tagName.toLowerCase())+(tx?'"'+tx+'"':''); }
function _strokePts(g){ const tag=g.tagName.toLowerCase(); if(!/^(line|polyline|path|polygon|rect|circle|ellipse)$/.test(tag)||!g.getTotalLength) return null;
  const cs=getComputedStyle(g); const filled=tag!=='line'&&cs.fill!=='none'&&cs.fill!=='rgba(0, 0, 0, 0)'&&+cs.fillOpacity>0.05; if(filled) return null;
  const L=g.getTotalLength(); if(!(L>0)) return null; let drawn=L; const da=g.getAttribute('stroke-dasharray'), off=+(g.getAttribute('stroke-dashoffset')||0);
  if(da&&!g.getAttribute('pathLength')){ const v=da.split(/[ ,]+/).map(Number); if(v.length===2&&Math.abs(v[0]-L)<1) drawn=L-off; }
  const M=g.getScreenCTM(), pts=[], n=Math.min(600,Math.max(8,Math.round(drawn/4)));
  for(let i=0;i<=n;i++){ const q=g.getPointAtLength(drawn*i/n); pts.push([M.a*q.x+M.c*q.y+M.e, M.b*q.x+M.d*q.y+M.f]); } return pts; }
function _clipByAncestors(n,r){ let L=r.left,T=r.top,R=r.right,B=r.bottom; for(let e=n;e&&e!==document.body;e=e.parentElement){ const cp=e.style&&e.style.clipPath; if(!cp||!cp.startsWith('inset(')) continue;
    const v=cp.slice(6).split(/[ )]/).filter(Boolean).map(parseFloat); const [t,rr,b,l]=[v[0],v[1]??v[0],v[2]??v[0],v[3]??v[1]??v[0]]; const a=e.getBoundingClientRect();
    const px=(val,i,full)=>/%/.test(cp.slice(6).split(/[ )]/).filter(Boolean)[i]||'')?val/100*full:val;
    L=Math.max(L,a.left+px(l,3,a.width)); T=Math.max(T,a.top+px(t,0,a.height)); R=Math.min(R,a.right-px(rr,1,a.width)); B=Math.min(B,a.bottom-px(b,2,a.height)); }
  return (R-L>0&&B-T>0)?{left:L,top:T,right:R,bottom:B,width:R-L,height:B-T}:null; }
function overlaps(){ const items=[]; const W=$('world'), H=$('hud'), safe=[];
  const push=(n,r,own,txt=false)=>{ if(!r||r.width<=0&&r.height<=0) return; r=_clipByAncestors(n,r); if(!r) return; const x0=Math.max(0,r.left-2),y0=Math.max(0,r.top-2),x1=Math.min(FW,r.right+2),y1=Math.min(FH,r.bottom+2);
    if(txt&&!CAM_MOVING&&(r.left<SAFE.x0-1||r.top<SAFE.y0-1||r.right>SAFE.x1+1||r.bottom>SAFE.y1+1)&&r.right>0&&r.left<FW&&r.bottom>0&&r.top<FH) safe.push([_name(own)+'/'+_name(n),'SAFE-ZONE',Math.round(r.left),Math.round(r.top)]);
    if(x1-x0<1||y1-y0<1) return; items.push({own,x0,y0,x1,y1,n,t:txt}); };
  const walkTxt=(root,own)=>{ const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let tn; while(tn=tw.nextNode()){ if(!tn.textContent.trim()) continue; const pe=tn.parentElement; if(pe.closest('svg')||pe.closest('[data-nov]')) continue; if(_vis(pe)<0.05) continue; const rg=document.createRange(); rg.selectNodeContents(tn); for(const r of rg.getClientRects()) push(pe,r,own,true); } };
  for(const top of [...W.children,...H.children]){ if(top.id==='paper'||top.classList.contains('bg')||top.dataset.nov!=null) continue; const own=top._owner||top;
    walkTxt(top,own);
    for(const e of top.querySelectorAll('.chip,.chipcol,img,canvas')) if(_vis(e)>0.05&&!e.closest('.bg')) push(e,e.getBoundingClientRect(),own);
    if(top.matches('.photo,.swatch,.scrim')&&_vis(top)>0.05) push(top,top.getBoundingClientRect(),own);
    const svgs=top.tagName.toLowerCase()==='svg'?[top]:[...top.querySelectorAll('svg')];
    for(const sv of svgs) for(const g of sv.querySelectorAll(GEO)){ if(g.closest('defs,pattern,clipPath,mask,filter')||g.closest('[data-nov]')) continue; if(_vis(g)<0.05) continue;
      const da=g.getAttribute('stroke-dasharray'), off=+g.getAttribute('stroke-dashoffset'); if(da&&off>0&&off>=parseFloat(da)*0.999) continue; push(g,g.getBoundingClientRect(),_ownerOf(sv)||own,g.tagName.toLowerCase()==='text'); const L=items[items.length-1]; if(L&&L.n===g){ L.sub=g.closest('g[id]')||g; L.txt=g.tagName.toLowerCase()==='text'; L.pts=_strokePts(g); } } }
  const hits=[]; for(let i=0;i<items.length;i++) for(let j=i+1;j<items.length;j++){ const a=items[i],b=items[j]; if(a.own===b.own && !((a.txt||b.txt) && a.sub && b.sub && a.sub!==b.sub && !a.sub.contains(b.sub) && !b.sub.contains(a.sub))) continue;
    // text on a scrim is intended; a scrim against anything else is not tested
    if((a.n.classList&&a.n.classList.contains('scrim'))||(b.n.classList&&b.n.classList.contains('scrim'))) continue;
    if(a.own===b.own){ const box=e=>/^(rect|circle|ellipse|polygon)$/i.test(e.n.tagName); const inside=(o,i)=>i.x0>=o.x0-2&&i.y0>=o.y0-2&&i.x1<=o.x1+2&&i.y1<=o.y1+2; if((box(a)&&inside(a,b))||(box(b)&&inside(b,a))) continue; }
    if(a.pts&&b.pts) continue;   // line crossing line = drawing
    if(a.pts||b.pts){ const P=a.pts?a:b, Q=a.pts?b:a; let k=0; for(const [x,y] of P.pts) if(x>Q.x0&&x<Q.x1&&y>Q.y0&&y<Q.y1) k++; if(k>=2) hits.push([_name(a.own)+'/'+_name(a.n),_name(b.own)+'/'+_name(b.n),k,'pts']); continue; }
    const w=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0), h=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0); if(w>2&&h>2&&w*h>16) hits.push([_name(a.own)+'/'+_name(a.n),_name(b.own)+'/'+_name(b.n),Math.round(w),Math.round(h)]); }
  return hits.concat(safe); }
