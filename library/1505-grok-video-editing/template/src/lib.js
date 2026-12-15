// Brand-themed drawing helpers (Canvas 2D). Colours/fonts come from theme.json.
import { CLIPFPS, CLIPFRAMES } from './clips.js';
import { T, F } from './theme.js';
export { F };
const c = T.colors;
export const C = { bg:c.bg, deep:c.deep, green:c.primary, g2:c.primary2, mint:c.soft, text:c.text, line:c.line, gold:c.accent, muted:c.muted };
export const G = a => `rgba(${T.glowRGB},${a})`;
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const prog=(t,s,d)=>clamp((t-s)/d);
export const easeOut=u=>1-Math.pow(1-u,3);
export const easeInOut=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
export const back=u=>{const k=1.6;return 1+(k+1)*Math.pow(u-1,3)+k*Math.pow(u-1,2);};
// background: drifting brand grid + radial glow + vignette
export function bg(ctx,W,H,t,{gx=.5,gy=.42,glow=.16}={}){
  ctx.fillStyle=C.bg;ctx.fillRect(0,0,W,H);
  ctx.save();ctx.strokeStyle=G(.05);ctx.lineWidth=1;const s=80,off=(t*8)%s;
  for(let x=-s+off;x<W+s;x+=s){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();}
  for(let y=-s+off;y<H+s;y+=s){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}
  ctx.restore();
  const r=ctx.createRadialGradient(W*gx,H*gy,0,W*gx,H*gy,W*.6);
  r.addColorStop(0,G(glow));r.addColorStop(.5,G(glow*.25));r.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=r;ctx.fillRect(0,0,W,H);
  const v=ctx.createRadialGradient(W/2,H/2,H*.4,W/2,H/2,W*.75);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.7)');
  ctx.fillStyle=v;ctx.fillRect(0,0,W,H);
}
export function text(ctx,str,x,y,{font=F.d7,size=96,color=C.text,align='center',a=1,dy=0,glow=0,spacing=0}={}){
  if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.font=`${size}px ${font}`;ctx.textAlign=align;ctx.textBaseline='middle';
  if(spacing)ctx.letterSpacing=spacing+'px';
  if(glow){ctx.shadowColor=G(.6);ctx.shadowBlur=glow;}
  ctx.fillStyle=color;ctx.fillText(str,x,y+dy);ctx.restore();
}
export function reveal(ctx,str,x,y,t,s,o={}){const u=easeOut(prog(t,s,.6));text(ctx,str,x,y,{...o,a:u*(o.a??1),dy:(1-u)*40});}
export function outAlpha(t,dur,len=.45){return clamp((dur-t)/len);}
export function rrect(ctx,x,y,w,h,r){ctx.beginPath();ctx.roundRect(x,y,w,h,r);}
export function kicker(ctx,str,x,y,a=1,align='center'){text(ctx,str,x,y,{font:F.d6,size:24,color:C.green,a,align,spacing:6});}
export function pill(ctx,str,cx,cy,a=1,{size=30,fill=G(.08),stroke=G(.45),color=C.mint}={}){
  if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.font=`${size}px ${F.d6}`;const w=ctx.measureText(str).width+size*1.6,h=size*2;
  rrect(ctx,cx-w/2,cy-h/2,w,h,h/2);ctx.fillStyle=fill;ctx.fill();ctx.strokeStyle=stroke;ctx.lineWidth=2;ctx.stroke();
  ctx.fillStyle=color;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(str,cx,cy+1);ctx.restore();return w;
}
const cache=new Map();
function loadImg(src){if(cache.has(src))return cache.get(src);const p=new Promise((res,rej)=>{const i=new Image();i.onload=()=>res(i);i.onerror=rej;i.src=src;});cache.set(src,p);if(cache.size>40){cache.delete(cache.keys().next().value);}return p;}
export async function logo(){try{return await loadImg('/'+T.logo);}catch{return null;}}
export async function clipFrame(id,t){const n=CLIPFRAMES[id];const i=Math.min(n,Math.max(1,1+Math.floor(t*CLIPFPS)));return loadImg(`/assets/clips/${id}/${String(i).padStart(5,'0')}.jpg`);}
// browser-window mockup around a recorded screen clip
export async function device(ctx,id,t,cx,cy,w,{a=1,scale=1,rot=0,url='localhost:3000'}={}){
  if(a<=0)return;const img=await clipFrame(id,t);const h=w*img.height/img.width,bar=44;
  ctx.save();ctx.globalAlpha=a;ctx.translate(cx,cy);ctx.scale(scale,scale);ctx.rotate(rot);
  const x=-w/2,y=-(h+bar)/2;
  ctx.shadowColor=G(.35);ctx.shadowBlur=80;rrect(ctx,x,y,w,h+bar,18);ctx.fillStyle=C.deep;ctx.fill();ctx.shadowBlur=0;
  ctx.strokeStyle=G(.35);ctx.lineWidth=2;ctx.stroke();
  [0,1,2].forEach(i=>{ctx.beginPath();ctx.arc(x+26+i*22,y+bar/2,6,0,7);ctx.fillStyle=i==2?C.green:'#3a3a3a';ctx.fill();});
  rrect(ctx,x+110,y+10,w-220,bar-20,12);ctx.fillStyle='rgba(255,255,255,.06)';ctx.fill();
  ctx.font=`18px ${F.t4}`;ctx.fillStyle=C.muted;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(url,0,y+bar/2+1);
  ctx.save();rrect(ctx,x,y+bar,w,h,{lowerLeft:18,lowerRight:18,upperLeft:0,upperRight:0});ctx.clip();ctx.drawImage(img,x,y+bar,w,h);ctx.restore();
  ctx.restore();
}
export function featureTitle(ctx,t,dur,num,title,sub){
  const a=outAlpha(t,dur);
  kicker(ctx,`STEP ${num}`,120,300,easeOut(prog(t,.1,.5))*a,'left');
  const lines=title.split('\n');lines.forEach((l,i)=>reveal(ctx,l,120,370+i*84,t,.2+i*.12,{size:72,align:'left',a,color:i==lines.length-1?C.green:C.text}));
  const y0=370+lines.length*84+20;
  sub.split('\n').forEach((l,i)=>reveal(ctx,l,120,y0+i*44,t,.55+i*.08,{font:F.t4,size:32,color:C.muted,align:'left',a}));
}
