// NEXORA Cinematic Camera Engine: deterministic eased keyframe and spline sampling.
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const smoother=t=>{t=clamp(t);return t*t*t*(t*(t*6-15)+10);};
const mix=(a,b,t)=>a+(b-a)*t;
function catmull(points,u){
  if(!points?.length)return [0,0,0];if(points.length===1)return [...points[0]];
  const n=points.length-1,x=clamp(u)*n,i=Math.min(n-1,Math.floor(x)),t=x-i;
  const p0=points[Math.max(0,i-1)],p1=points[i],p2=points[i+1],p3=points[Math.min(n,i+2)];
  return p1.map((_,k)=>.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t*t*t));
}
export function sampleCinematicCamera(keys,t,shot={},scene={}){
  if(Array.isArray(keys)&&keys.length){
    const sorted=[...keys].sort((a,b)=>Number(a.time)-Number(b.time));
    if(t<=Number(sorted[0].time))return {...sorted[0]};
    if(t>=Number(sorted.at(-1).time))return {...sorted.at(-1)};
    for(let i=0;i<sorted.length-1;i++){
      const a=sorted[i],b=sorted[i+1];if(t<Number(a.time)||t>Number(b.time))continue;
      const linear=clamp((t-Number(a.time))/Math.max(.0001,Number(b.time)-Number(a.time)));
      const curve=String(a.easing||b.easing||'smootherstep').toLowerCase();
      const u=curve==='linear'?linear:curve==='ease-in'?linear*linear:curve==='ease-out'?1-(1-linear)**3:smoother(linear);
      const positions=sorted.map(k=>k.position||[4,2.5,9]);
      const targets=sorted.map(k=>k.target||[0,1,0]);
      const pos=catmull(positions,(i+u)/(sorted.length-1));
      const target=catmull(targets,(i+u)/(sorted.length-1));
      const out={position:pos,target,fov:mix(Number(a.fov||40),Number(b.fov||a.fov||40),u),roll:mix(Number(a.roll||0),Number(b.roll||0),u)};
      if(a.focusDistance!==undefined||b.focusDistance!==undefined)out.focusDistance=mix(Number(a.focusDistance||0),Number(b.focusDistance||a.focusDistance||0),u);
      return out;
    }
  }
  const movement=String(shot.cameraMovement||shot.camera?.movement||'slow push-in').toLowerCase();
  const start=Number(shot.startSeconds||0),duration=Math.max(.01,Number(shot.durationSeconds||1)),u=clamp((t-start)/duration);
  const z=movement.includes('pull')?11:movement.includes('orbit')?8.5:9.5;
  const orbit=movement.includes('orbit')?Math.sin(u*Math.PI*2)*1.3:0;
  const push=movement.includes('push')||movement.includes('dolly')?1.15*u:0;
  const track=movement.includes('tracking')||movement.includes('track')?Math.sin(u*Math.PI)*.9:0;
  const crane=movement.includes('crane')?Math.sin(u*Math.PI)*.8:0;
  return {position:[3+orbit+track,2.3+crane,z-push],target:[0,1.05,0],fov:movement.includes('close')?32:38,roll:0};
}
export function cameraShakeAt(t,events=[]){
  let shake=0;
  for(const e of events){const dt=t-Number(e.time||0);if(dt>=0&&dt<.24)shake=Math.max(shake,Number(e.strength||.12)*Math.exp(-dt*17)*Math.sin(dt*88));}
  return shake;
}
