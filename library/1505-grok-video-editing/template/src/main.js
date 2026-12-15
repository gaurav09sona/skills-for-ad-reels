import { W, H, scenes, captions } from './data.js';
import { loadFonts, F, T } from './theme.js';
const scale = Number(new URLSearchParams(location.search).get('scale')) || 1;
const canvas = document.getElementById('c');
canvas.width = Math.max(2, 2 * Math.round(W * scale / 2));
canvas.height = Math.max(2, 2 * Math.round(H * scale / 2));
const ctx = canvas.getContext('2d');
await loadFonts();
const mods = await Promise.all(scenes.map(s => import(`./scenes/${s.scene}.js`)));
// burned-in caption pill, bottom centre
function caption(t){
  for(const [s,e,str] of captions){ if(t<s||t>=e)continue;
    const a=Math.min(1,(t-s)/.25,(e-t)/.25);ctx.save();ctx.globalAlpha=a;ctx.font=`38px ${F.d6}`;
    const w=ctx.measureText(str).width+64,h=72,x=(W-w)/2,y=H-130;
    ctx.beginPath();ctx.roundRect(x,y,w,h,14);ctx.fillStyle='rgba(1,1,1,.78)';ctx.fill();ctx.strokeStyle=`rgba(${T.glowRGB},.35)`;ctx.lineWidth=2;ctx.stroke();
    ctx.fillStyle=T.colors.text;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(str,W/2,y+h/2+2);ctx.restore();}
}
window.renderFrame = async t => {
  ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle=T.colors.bg;ctx.fillRect(0,0,canvas.width,canvas.height);
  for (let i=0;i<scenes.length;i++) {
    const s=scenes[i];if(t<s.start || t>=s.end)continue;
    ctx.save();ctx.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);
    await mods[i].draw(ctx,t-s.start,{W,H,scale,dur:s.end-s.start,t,p:s.props||{}});ctx.restore();
  }
  ctx.save();ctx.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);caption(t);ctx.restore();
};
window.grab=(type,quality=.95)=>canvas.toDataURL(type,quality);
window.__ready=true;
