// NEXORA deterministic motion helpers. Frame time is absolute project seconds.
export const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
export const lerp=(a,b,t)=>a+(b-a)*t;
export const smootherstep=t=>{t=clamp(t);return t*t*t*(t*(t*6-15)+10);};
export const easeOut=t=>1-Math.pow(1-clamp(t),3);
export const easeIn=t=>Math.pow(clamp(t),3);
export const backOut=(t,s=1.45)=>{t=clamp(t)-1;return 1+t*t*((s+1)*t+s);};
export const spring=(t,frequency=3.4,damping=6.5)=>1-Math.exp(-damping*Math.max(0,t))*Math.cos(frequency*2*Math.PI*Math.max(0,t));
export function catmullRom(points,u){
  if(!points?.length)return [0,0,0]; if(points.length===1)return [...points[0]];
  const n=points.length-1,x=clamp(u)*n,i=Math.min(n-1,Math.floor(x)),t=x-i;
  const p0=points[Math.max(0,i-1)],p1=points[i],p2=points[i+1],p3=points[Math.min(n,i+2)];
  return p1.map((_,k)=>.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t*t*t));
}
export function phaseProgress(phases,t,fallbackStart,fallbackEnd){
  if(!Array.isArray(phases)||!phases.length)return {phase:'action',progress:clamp((t-fallbackStart)/Math.max(.001,fallbackEnd-fallbackStart))};
  const p=phases.find(x=>t>=Number(x.start)&&t<=Number(x.end))||phases.at(-1);
  return {phase:p.phase,progress:clamp((t-Number(p.start))/Math.max(.001,Number(p.end)-Number(p.start)))};
}
export function idleMotion(t,seed=1){return {breath:.014*Math.sin(t*1.65+seed*.7),sway:.018*Math.sin(t*1.1+seed),head:.012*Math.sin(t*.83+seed*1.7),blink:Math.pow(Math.max(0,Math.sin((t+seed*.31)*Math.PI/2.1)),36)};}
export function stepCycle(t,rate=2.65,phase=0){const p=(t*rate+phase)%(Math.PI*2);return {phase:p,sin:Math.sin(p),lift:Math.max(0,Math.sin(p)),plant:Math.max(0,Math.cos(p))};}
export function attackEnvelope(u){
  u=clamp(u); const anticipation=1-smootherstep(u/.22);
  const strike=smootherstep((u-.22)/.18);
  const overshoot=Math.exp(-Math.pow((u-.48)/.13,2));
  const recovery=smootherstep((u-.62)/.38);
  return {anticipation,strike:Math.max(0,strike)*(1-recovery*.18),overshoot,recovery};
}
