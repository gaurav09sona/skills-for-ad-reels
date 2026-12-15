// MIT. Original timing studies. No package installation, network access or subprocesses.
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const ink = '#192036', sand = '#f6e5bb', glow = '#ff7142', sky = '#84d8cc', teal = '#326867';
const circle = (x,y,r,fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`;
const rect = (x,y,w,h,fill) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`;
const path = (d,fill) => `<path d="${d}" fill="${fill}"/>`;
const line = (d,stroke,w=3) => `<path d="${d}" stroke="${stroke}" stroke-width="${w}" fill="none"/>`;
const repeat = (n,fn) => Array.from({length:n},(_,i)=>fn(i)).join('');
const ring = (x,y,r,w,c) => circle(x,y,r,c)+circle(x,y,r-w,ink);
const canyon = path('M0 250H212L240 360H0ZM442 235H640V360H420Z',teal);
const bird = (x,y,wing) => `<g transform="translate(${x} ${y})">`+
  path('M-42 -21Q-17 -12 3 -33Q28 -50 31 -21Q25 23 -19 0Z',sand)+
  path(wing?'M-4 -16L-40 -69L-40 -20Z':'M-4 -16L-30 -9L-13 0Z',glow)+
  path('M30 -27L47 -20L29 -17Z',glow)+circle(19,-28,3,ink)+line('M0 0V10M8 0V10',glow,2)+'</g>';
const ui = rect(65,39,510,282,sand)+rect(65,39,88,282,teal)+
  repeat(4,i=>rect(81,70+31*i,50-i*6,7,sky))+rect(181,67,125,13,ink);
const cell = (x,y) => rect(x,y,103,63,sky)+path(`M${x} ${y+63}l30 -34l15 10l21 -25l37 49Z`,teal);
const fan = (x,y) => repeat(8,i=>`<g transform="translate(${x} ${y}) rotate(${45*i})">`+
  path('M0 -12Q-44 -55 -8 -89Q-18 -60 19 -17Z',sky)+'</g>')+circle(x,y,18,glow);
const stream = repeat(3,i=>line(`M35 ${130+50*i}h145l-12 -7m12 7l-12 7`,sand));
const studies = {
  launch: {
    brief:'Reveal how a single gesture can direct a whole film.',
    idea:'A signal passes through a series of invisible stages and emerges as a landscape.',
    style:'One orange sun travels through blue-black space. Match its position across the cut.',
    hz:440,
    beats:[
      ['spark','Make the initiating signal visible','Locked macro. Hold for the attack','A breath and a single note','motion',
        line('M0 180H191L203 139L215 217L226 180H302',sky)+circle(320,180,13,glow)],
      ['shape','Show construction along the optical axis','Push through the stacked gates','Layer a harmonic at each gate','blender',
        repeat(5,i=>line(`M${38+i*51} ${25+i*28}h${564-i*102}v${310-i*56}h-${564-i*102}Z`,i%2?teal:sky))+circle(320,180,35,glow)],
      ['world','Resolve the signal into a sun','Match cut to a still horizon','Resolve to wind and water','hybrid',
        circle(320,180,73,glow)+path('M0 142L231 218L410 211L640 100V360H0Z',teal)+rect(0,229,640,131,sky)+
        repeat(6,i=>rect(246+9*i,231+i*16,148-18*i,8,sand))]
    ]
  },
  product: {
    brief:'Show a precision dial moving into its detent.',
    idea:'The index mark becomes a hand that stops on the beat.',
    style:'Black anodized shell with a warm enamel index. Maintain a key from above left.',
    hz:660,
    beats:[
      ['edge','Introduce the machined edge','Slide across the bevel at grazing incidence','Metal scrape','blender',
        ring(380,458,405,16,sand)+ring(380,458,369,3,sky)+rect(374,68,12,56,glow)],
      ['index','Explain the detent','Orbit into an overhead view','Ratchet then a dry click','blender',
        ring(320,275,241,12,sand)+repeat(17,i=>`<g transform="rotate(${i*10-80} 320 275)">`+rect(317,60,6,16,sky)+'</g>')+line('M320 273L320 90',glow,11)],
      ['dial','Confirm that the pointer is aligned','Pull back and lock the face square','Let the last click decay','footage',
        ring(320,180,130,9,sand)+ring(320,180,103,2,sky)+rect(315,56,10,129,glow)+circle(320,180,16,sand)]
    ]
  },
  architecture: {
    brief:'Lead the viewer from a shaded passage into an open courtyard.',
    idea:'A vertical sliver of sunlight expands until it fills the frame.',
    style:'Warm stone and deep shade. Keep the sun at screen right and horizon at eye level.',
    hz:196,
    beats:[
      ['passage','Establish the vanishing point','Walk at eye level toward the slit','Close dry footsteps','blender',
        path('M298 54H343V244L502 360H132L298 244Z',sand)+rect(298,54,45,104,sky)],
      ['threshold','Reveal the depth of the opening','Travel through the jamb without panning','Open the reverb on the first step outside','blender',
        rect(160,0,320,360,sky)+circle(409,97,36,sand)+path('M160 186H480V360H160Z',sand)+path('M0 0H82L160 65V360H0Z',teal)+path('M160 186L440 360H160Z',glow)],
      ['court','Orient the viewer by the reflecting pool','Ease to rest before the water edge','Birds far left, water in front','hybrid',
        rect(0,0,640,360,sky)+circle(460,84,38,sand)+rect(0,164,640,196,sand)+path('M0 80L177 132V184L0 246Z',glow)+path('M242 200H421L560 360H95Z',teal)+line('M390 228h52m-30 20h41',sand)]
    ]
  },
  character: {
    brief:'Let a hesitant bird decide to cross the gap without dialogue.',
    idea:'Anticipation lasts longer than the jump.',
    style:'Read the silhouette first. The bird always advances left to right.',
    hz:784,
    beats:[
      ['look','Make the gap and hesitation clear','Frame both ledges together','Hold the air still','blender',canyon+bird(172,240,false)],
      ['leap','Show the commitment','Keep the horizon still as the bird lifts','A short flutter','blender',canyon+bird(317,114,true)],
      ['land','Land and look back at the distance','Leave a beat after the landing','Two soft taps','blender',canyon+bird(492,225,false)]
    ]
  },
  technical: {
    brief:'Explain what a fan does inside a duct.',
    idea:'Follow one air parcel through the hidden rotor.',
    style:'Section drawing on ink. Keep flow left to right. Treat the drawing as a schematic.',
    hz:147,
    beats:[
      ['inlet','Establish the inlet','Track parallel with the inlet','Low rush from left','procedural',
        stream+rect(198,61,370,238,teal)+rect(198,61,15,238,sky)],
      ['section','Expose the rotor','Rotate to the rotor axis for the cutaway','Reveal blade rhythm','blender',ring(320,180,118,7,sand)+fan(320,180)],
      ['flow','Reconnect the outlet to the inlet','Return to the original side','Pan rush through to exit','procedural',
        stream+line('M188 61H468M188 299H468',sand,7)+rect(310,73,23,214,sky)+circle(321,180,26,glow)+
        repeat(3,i=>line(`M359 ${130+i*50}h235l-14 -7m14 7l-14 7`,sky))]
    ]
  },
  software: {
    brief:'Storyboard one fictional layout action pending actual capture.',
    idea:'Use an unmoving selection to show exactly which three tiles change.',
    style:'Hold the canvas steady. Keep the selected object and control legible.',
    hz:523,
    beats:[
      ['before','Show the alignment problem','Frame the workspace and visible control','Quiet room','footage',
        ui+cell(181,140)+cell(307,174)+cell(433,105)+rect(442,267,94,30,teal)],
      ['action','Identify one click','Anchor the crop on the selected control','Click on pointer down','footage',
        ui+cell(181,140)+cell(307,174)+cell(433,105)+rect(442,267,94,30,glow)+path('M491 280L530 303L512 305L505 321Z',ink)],
      ['after','Prove the result','Return to the exact opening crop','Leave room to read','footage',
        ui+cell(181,140)+cell(307,140)+cell(433,140)+rect(442,267,94,30,teal)+line('M181 210H536',glow)]
    ]
  }
};

function strike(hz) {
  const size=12000, wav=Buffer.alloc(44+2*size);
  wav.write('RIFF'); wav.writeUInt32LE(wav.length-8,4); wav.write('WAVEfmt ',8);
  wav.writeUInt32LE(16,16); wav.writeUInt16LE(1,20); wav.writeUInt16LE(1,22);
  wav.writeUInt32LE(48000,24); wav.writeUInt32LE(96000,28); wav.writeUInt16LE(2,32);
  wav.writeUInt16LE(16,34); wav.write('data',36); wav.writeUInt32LE(2*size,40);
  for(let i=0;i<size;i++){
    const t=i/48000, envelope=Math.min(1,i/96,(size-i)/480)*Math.exp(-18*t);
    wav.writeInt16LE(Math.round(18000*envelope*Math.sin(2*Math.PI*hz*t)),44+i*2);
  }
  return wav;
}
const [kind,dir] = process.argv.slice(2);
if (!Object.hasOwn(studies,kind)||!dir) throw Error('Supply '+Object.keys(studies).join('|')+' and a new destination');
const {brief,idea,style,beats,hz}=studies[kind];
mkdirSync(dir);
mkdirSync(join(dir,'assets'));
const save = (path,data) => writeFileSync(join(dir,path),data,{flag:'wx'});
save('LICENSE',readFileSync(new URL('../assets/LICENSE',import.meta.url)));
const assets=[];
function media(id,ext,body){
  const path='assets/'+id+'.'+ext;
  save(path,body);
  assets.push({id,path,sha256:createHash('sha256').update(body).digest('hex'),
    rights:'licensed',redistribute:true,attribution:'Original Halleyfy timing study. MIT. See LICENSE.'});
  return id;
}
const shots=beats.map(([id,purpose,camera,sound,method,art],i)=>({
  id,purpose,camera,sound,method,frames:(kind==='character'?[72,18,54]:[48,36,60])[i],
  board:media('plate-'+id,'svg','<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">'+rect(0,0,640,360,ink)+art+'</svg>'),
  continuity:i?[beats[i-1][0]]:[]
}));
const direction={version:1,project:kind,brief,concepts:[{id:'study',idea}],selected:'study',
  rationale:'Test the visual change between '+shots[0].id+' and '+shots[2].id+' with one audible accent.',
  style,fps:24,width:640,height:360,assets,shots,
  cues:[{id:'accent',shot:shots[kind==='character'?2:1].id,asset:media('tone','wav',strike(hz)),
    offset:0,frames:6,role:'effect',gainDb:-6}]};
save('direction.json',JSON.stringify(direction,null,2)+'\n');
save('sources.json',JSON.stringify({study:kind,source:'halleyfy-director/scripts/board.mjs',
  generator_sha256:createHash('sha256').update(readFileSync(new URL(import.meta.url))).digest('hex'),
  role:'Fictional timing proxies only',license:'MIT',uploads:false,cost_usd:0,assets},null,2)+'\n');
