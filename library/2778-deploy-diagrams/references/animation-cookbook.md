# Animation cookbook

Copy-paste recipes for every technique in the diagram family. All examples are
written **quote-safe** (single quotes, no double-quotes, no backslashes) so they
drop straight into a Webflow embed. Namespace ids/classes per diagram.

## Table of contents
1. The SVG build helper + IntersectionObserver gate
2. Draw-on paths (self-drawing lines)
3. Flowing pulses along a path (animateMotion + mpath)
4. The glowing agent core
5. Converging bezier "bus" (many inputs → one core)
6. State cycling / active selection (the LONG/SHORT/CLOSE picker)
7. Count-up numbers
8. Needle / gauge with spring easing
9. Clock hand + arc fill (the "wait" phase)
10. CSS keyframes reference
11. Trailing-stop / price-line chart
12. Performance-safe patterns

---

## 1. The SVG build helper + IntersectionObserver gate

Everything is built in JS so timing and stagger are programmable. Build lazily so
the draw-on actually plays when the user arrives at it.

```html
<script>
(function(){
 var NS='http://www.w3.org/2000/svg';
 function el(t,a){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);return e;}
 function build(){
   var s=document.getElementById('vpxconv');
   /* ...build scene into s... */
 }
 var host=document.querySelector('.vpx');
 if('IntersectionObserver' in window){
   var io=new IntersectionObserver(function(es){es.forEach(function(en){
     if(en.isIntersecting){build();io.disconnect();}});},{threshold:.2});
   io.observe(host);
 } else build();
})();
</script>
```

Why: building on-view means the draw-on animation starts when it's seen, not
silently during page load where the user misses it. `disconnect()` guarantees it
builds once.

## 2. Draw-on paths (self-drawing lines)

Set the dash array to the path's own length, offset it fully, then transition the
offset to 0. The stroke appears to draw itself.

```js
var p=el('path',{d:'M60 208 L120 196 L214 172 L318 150 L534 96 L590 78',
  fill:'none',stroke:'#5B61E0','stroke-width':3,'stroke-linecap':'round','stroke-linejoin':'round'});
s.appendChild(p);
var len=p.getTotalLength();
p.style.strokeDasharray=len;
p.style.strokeDashoffset=len;
p.style.transition='stroke-dashoffset 1.5s cubic-bezier(.3,.7,.2,1)';
setTimeout(function(){p.style.strokeDashoffset=0;},80);   /* next tick so transition applies */
```

Stagger multiple paths by delaying each: `'... 1.2s cubic-bezier(.3,.7,.2,1) '+(i*0.08)+'s'`.

## 3. Flowing pulses along a path (animateMotion + mpath)

A small blurred dot travels the path on a loop — this is what makes a static line
feel like a live feed. Run 2–3 per path with staggered `begin`.

```js
/* glow filter, once, in <defs> */
var f=el('filter',{id:'vpxglow',x:'-70%',y:'-70%',width:'240%',height:'240%'});
f.appendChild(el('feGaussianBlur',{stdDeviation:2.2})); defs.appendChild(f);

/* the path must have an id */
var path=el('path',{d:dStr,fill:'none',stroke:'rgba(75,79,176,.30)','stroke-width':1.3,id:'vpxcp'+i});
s.appendChild(path);

for(var k=0;k<3;k++){
  var pu=el('circle',{r:2.9,fill:'#5B61E0',filter:'url(#vpxglow)'});
  var am=el('animateMotion',{dur:(2.6+i*0.12)+'s',repeatCount:'indefinite',begin:(i*0.16+k*0.85)+'s'});
  var mp=el('mpath',{});
  mp.setAttributeNS('http://www.w3.org/1999/xlink','href','#vpxcp'+i);  /* older browsers */
  mp.setAttribute('href','#vpxcp'+i);                                    /* modern */
  am.appendChild(mp); pu.appendChild(am); s.appendChild(pu);
}
```

Gotcha: you MUST set the mpath href both ways or it silently fails somewhere.
The pulse travels from the path's start point to its end point, so orient your
`d` string in the direction you want flow (inputs→core, or core→outputs).

## 4. The glowing agent core

A filled circle with an expanding, fading ring — the system's "mind". A radial
gradient here is fine because it's a *mark*, not a background.

```js
var g=el('radialGradient',{id:'vpxcore'});
g.appendChild(el('stop',{offset:0,'stop-color':'#C4C7FF'}));
g.appendChild(el('stop',{offset:.5,'stop-color':'#5B61E0'}));
g.appendChild(el('stop',{offset:1,'stop-color':'#383C8A'}));
defs.appendChild(g);

s.appendChild(el('circle',{cx:cx,cy:cy,r:47,fill:'none',stroke:'rgba(91,97,224,.20)','stroke-width':1}));
var ring=el('circle',{cx:cx,cy:cy,r:34,fill:'none',stroke:'rgba(91,97,224,.42)','stroke-width':1.5});
ring.appendChild(el('animate',{attributeName:'r',values:'32;50;32',dur:'3.2s',repeatCount:'indefinite'}));
ring.appendChild(el('animate',{attributeName:'stroke-opacity',values:'.55;0;.55',dur:'3.2s',repeatCount:'indefinite'}));
s.appendChild(ring);
s.appendChild(el('circle',{cx:cx,cy:cy,r:27,fill:'url(#vpxcore)'}));

var t1=el('text',{x:cx,y:cy-2,'text-anchor':'middle','font-family':'Geistmono,monospace','font-size':10,fill:'#fff','letter-spacing':'.05em'});t1.textContent='AGENT';s.appendChild(t1);
var t2=el('text',{x:cx,y:cy+11,'text-anchor':'middle','font-family':'Geistmono,monospace','font-size':7.5,fill:'#E0E2FF','letter-spacing':'.12em'});t2.textContent='DECIDE';s.appendChild(t2);
```

## 5. Converging bezier "bus" (many inputs → one core)

Group labels on the left; each sends a smooth cubic bezier that eases into the
core's y. Draw them on with stagger, then run pulses along them.

```js
var coreX=748,coreY=220,gx=182,H=440;
groups.forEach(function(name,gi){
  var gy=60+gi*((H-120)/5);
  var tl=el('text',{x:64,y:gy+4,'font-family':'Geistmono,monospace','font-size':12,fill:'#4B4C66'});
  tl.textContent=name; s.appendChild(tl);
  var mid=(coreX+gx)/2;
  var d='M'+gx+' '+gy+' C'+mid+' '+gy+' '+mid+' '+coreY+' '+coreX+' '+coreY;  /* horizontal-in, horizontal-out */
  var pth=el('path',{d:d,fill:'none',stroke:'rgba(75,79,176,.30)','stroke-width':1.3,id:'vpxcp'+gi});
  s.appendChild(pth);
  var L=pth.getTotalLength();
  pth.style.strokeDasharray=L; pth.style.strokeDashoffset=L;
  pth.style.transition='stroke-dashoffset 1.2s cubic-bezier(.3,.7,.2,1) '+(gi*0.08)+'s';
  setTimeout(function(){pth.style.strokeDashoffset=0;},60);
  /* small input dots + 3 flowing pulses per path (recipe 3) */
});
```

The control points `mid,gy` and `mid,coreY` give the signature "S" that fans out
at the sources and collects horizontally into the core.

## 6. State cycling / active selection (the LONG / SHORT / CLOSE picker)

The agent visibly *chooses*. Build N output boxes + connector paths, then a
`pick(k)` that lights one and mutes the rest, advanced on an interval. CSS
transitions on the toggled attributes make it fade, not snap.

```js
var outs=[['LONG',150],['SHORT',220],['CLOSE',290]];
var bx=864,bw=106,bh=46,sx=coreX+47,sy=coreY;
var lines=[],boxes=[],labs=[],pulses=[];
outs.forEach(function(o,i){
  var cy=o[1],midx=(sx+bx)/2;
  var d='M'+sx+' '+sy+' C'+midx+' '+sy+' '+midx+' '+cy+' '+bx+' '+cy;
  var ln=el('path',{d:d,fill:'none',stroke:'rgba(75,79,176,.20)','stroke-width':1.4,'stroke-dasharray':'4 4',id:'vpxout'+i});
  ln.style.transition='stroke .45s,stroke-width .45s'; s.appendChild(ln); lines.push(ln);
  var pu=el('circle',{r:3,fill:'#5B61E0',filter:'url(#vpxglow)',opacity:0}); pu.style.transition='opacity .3s';
  var am=el('animateMotion',{dur:'1.15s',repeatCount:'indefinite'});
  var mp=el('mpath',{}); mp.setAttributeNS('http://www.w3.org/1999/xlink','href','#vpxout'+i); mp.setAttribute('href','#vpxout'+i);
  am.appendChild(mp); pu.appendChild(am); s.appendChild(pu); pulses.push(pu);
  var rc=el('rect',{x:bx,y:cy-bh/2,width:bw,height:bh,rx:12,fill:'#fff',stroke:'rgba(75,79,176,.28)','stroke-width':1.4});
  rc.style.transition='fill .45s,stroke .45s'; s.appendChild(rc); boxes.push(rc);
  var lb=el('text',{x:bx+bw/2,y:cy+6,'text-anchor':'middle','font-family':'Seasonserif,Georgia,serif','font-size':19,fill:'#9A9AAB'});
  lb.style.transition='fill .45s'; lb.textContent=o[0]; s.appendChild(lb); labs.push(lb);
});
function pick(k){for(var i=0;i<outs.length;i++){var a=i===k;
  lines[i].setAttribute('stroke',a?'#5B61E0':'rgba(75,79,176,.20)');
  lines[i].setAttribute('stroke-width',a?2.2:1.4);
  lines[i].setAttribute('stroke-dasharray',a?'0':'4 4');
  pulses[i].setAttribute('opacity',a?1:0);
  boxes[i].setAttribute('fill',a?'#5B61E0':'#fff');
  boxes[i].setAttribute('stroke',a?'#5B61E0':'rgba(75,79,176,.28)');
  labs[i].setAttribute('fill',a?'#fff':'#9A9AAB');}}
var pk=1; pick(pk); setInterval(function(){pk=(pk+1)%outs.length;pick(pk);},2000);
```

This is the pattern to reach for whenever "the agent selects one of several
options" — swap the labels/positions for any N-way decision.

## 7. Count-up numbers

```js
function countUp(node){
  var tg=+node.getAttribute('data-count'),dec=+(node.getAttribute('data-dec')||0),t0=null;
  function step(ts){if(!t0)t0=ts;var p=Math.min((ts-t0)/1300,1),e=1-Math.pow(1-p,3),v=tg*e;
    node.textContent=dec?v.toFixed(dec):Math.round(v).toLocaleString('en-US');
    if(p<1)requestAnimationFrame(step);else node.textContent=dec?tg.toFixed(dec):tg.toLocaleString('en-US');}
  requestAnimationFrame(step);
}
```

## 8. Needle / gauge with spring easing

easeOutBack gives a small overshoot so the needle "settles" like a real dial.

```js
var t0=null,from=cx,to=cx+0.33*(width/2);
function anim(ts){if(!t0)t0=ts;var p=Math.min((ts-t0)/1500,1);
  var c1=1.70158,c3=c1+1,pp=p-1,e=1+c3*pp*pp*pp+c1*pp*pp;   /* easeOutBack */
  var x=from+(to-from)*e; needle.setAttribute('x2',x);
  if(p<1)requestAnimationFrame(anim);}
setTimeout(function(){requestAnimationFrame(anim);},250);
```

## 9. Clock hand + arc fill (the "wait" phase)

Pure CSS. A hand rotates; an arc stroke grows via dasharray to imply a countdown.

```css
.vpx-hand{transform-box:view-box;transform-origin:75px 41px;animation:vpxspin 4.4s linear infinite;}
@keyframes vpxspin{to{transform:rotate(360deg);}}
.vpx-fill{animation:vpxfill 4.4s ease-in-out infinite;}
@keyframes vpxfill{0%{stroke-dasharray:8 130}50%{stroke-dasharray:118 20}100%{stroke-dasharray:8 130}}
```

## 10. CSS keyframes reference

```css
/* live pulsing dot */
@keyframes vpxp{0%{box-shadow:0 0 0 0 rgba(91,97,224,.5)}70%{box-shadow:0 0 0 8px rgba(91,97,224,0)}100%{box-shadow:0 0 0 0 rgba(91,97,224,0)}}
/* blinking terminal cursor */
@keyframes vpxblink{0%,49%{opacity:1}50%,100%{opacity:0}}
/* gentle float */
@keyframes vpxfloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
/* marching dashes along a static link (alternative to animateMotion pulses) */
@keyframes vpxdash{to{stroke-dashoffset:-20;}}
/* usage: stroke-dasharray:3 7; animation:vpxdash 1.1s linear infinite; */
/* needle nudge */
@keyframes vpxtip{0%,16%{transform:translateX(0)}54%,78%{transform:translateX(32px)}100%{transform:translateX(0)}}
```

## 11. Trailing-stop / price-line chart

Two draw-on paths (price + a stair-step stop that only ratchets up) plus a
dashed loss-limit floor and an optional faded area fill under the price.

```js
var price='M56 208 L214 172 L318 150 L424 126 L534 96 L590 78';
var stop ='M56 224 L150 224 L150 210 L236 210 L236 194 L392 176 L392 146 L590 118';
s.appendChild(el('line',{x1:40,y1:224,x2:600,y2:224,stroke:'#9A9AAB','stroke-width':1.4,'stroke-dasharray':'6 6','stroke-opacity':.7})); /* loss limit */
[ [stop,'#8487D6',2.2], [price,'#5B61E0',3] ].forEach(function(a){
  var p=el('path',{d:a[0],fill:'none',stroke:a[1],'stroke-width':a[2],'stroke-linecap':'round','stroke-linejoin':'round'});
  s.appendChild(p); var L=p.getTotalLength();
  p.style.strokeDasharray=L;p.style.strokeDashoffset=L;
  p.style.transition='stroke-dashoffset 1.5s cubic-bezier(.3,.7,.2,1)';
  setTimeout(function(){p.style.strokeDashoffset=0;},80);
});
```

## 12. Performance-safe patterns

- Build once (IntersectionObserver + disconnect). Don't rebuild on scroll.
- Prefer CSS/SMIL animation and attribute toggles over per-frame JS where you
  can; reserve `requestAnimationFrame` for count-ups and needle springs.
- Keep the number of simultaneously animating pulses reasonable (≤ ~20). Each is
  cheap, but hundreds add up on low-end devices.
- Respect `prefers-reduced-motion`: skip the intervals and long draws, render the
  final resting state directly.
