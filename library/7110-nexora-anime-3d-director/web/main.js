import * as THREE from "three";
import { GLTFLoader } from "./lib/examples/jsm/loaders/GLTFLoader.js";
import { VRMLoaderPlugin, VRMUtils } from "@pixiv/three-vrm";
import { VRMAnimationLoaderPlugin, createVRMAnimationClip } from "@pixiv/three-vrm-animation";
import * as Motion from "./motion.js";
import * as CinematicCamera from "./cinematic-camera.js";
import * as PhonemeViseme from "./phoneme-viseme.js";

const DATA_PATH = "./data";
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,t)=>a+(b-a)*clamp(t);
const smooth=(t)=>{t=clamp(t);return t*t*t*(t*(t*6-15)+10);};
const vec=(a,fallback=[0,0,0])=>new THREE.Vector3(...(Array.isArray(a)&&a.length===3?a:fallback));
const byId=(arr,id)=>arr.find(x=>x?.characterId===id);
let randomState=0x4e45584f;
function seedRandom(seedText="nexora"){
  randomState=2166136261>>>0;
  for(let i=0;i<seedText.length;i++)randomState=Math.imul(randomState^seedText.charCodeAt(i),16777619)>>>0;
}
function random(){randomState=(Math.imul(randomState,1664525)+1013904223)>>>0;return randomState/4294967296;}
let toonGradient=null;
function animeMaterial(color,roughness=.78,metalness=0,emissive=null){
  if(!toonGradient){
    const pixels=new Uint8Array([58,58,58,255,112,112,112,255,184,184,184,255,255,255,255,255]);
    toonGradient=new THREE.DataTexture(pixels,4,1,THREE.RGBAFormat);toonGradient.magFilter=THREE.NearestFilter;toonGradient.minFilter=THREE.NearestFilter;toonGradient.needsUpdate=true;
  }
  return new THREE.MeshToonMaterial({color,gradientMap:toonGradient,emissive:emissive||0x000000,emissiveIntensity:emissive?.45:0});
}

const canvas=document.querySelector("#c");
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:true,powerPreference:"high-performance"});
renderer.setPixelRatio(1);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFShadowMap;

let project={},motionPlan={},audioMotion={frames:[]},visemes={events:[]};
let W=720,H=1280,FPS=30,DURATION=45;
let scene,camera,world,portal,portalCore,portalParticles,avatars=[],mixers=[];
let dynamicLights=[];
let environmentGroups={};
let portalRevealAt=Infinity;
window.runtimeInfo={characters:[],warnings:[]};

function material(color,roughness=.72,metalness=0,emissive=null){
  return new THREE.MeshStandardMaterial({color,roughness,metalness,emissive:emissive||0x000000,emissiveIntensity:emissive?0.6:0});
}
function addMesh(parent,geometry,mat,pos=[0,0,0],rot=[0,0,0],cast=true){
  const m=new THREE.Mesh(geometry,mat);m.position.set(...pos);m.rotation.set(...rot);m.castShadow=cast;m.receiveShadow=true;parent.add(m);return m;
}
function segment(parent,radius,length,mat,y){
  const group=new THREE.Group();group.position.y=y;parent.add(group);
  const mesh=addMesh(group,new THREE.CapsuleGeometry(radius,Math.max(.02,length-radius*2),4,8),mat,[0,-length/2,0]);
  return group;
}
function createAvatar(character,index){
  const appearance=character.appearance||{};
  const skin=animeMaterial(appearance.skinColor||"#f0c5ad");
  const hair=animeMaterial(appearance.hairColor||"#181b2c");
  const cloth=animeMaterial(appearance.outfitColor||"#17243c");
  const accent=animeMaterial(appearance.accentColor||"#48d9ff",.6,0,appearance.accentColor||"#48d9ff");
  const dark=animeMaterial("#09111e");
  const eyeWhite=animeMaterial("#f6f8ff");
  const eyeMat=animeMaterial(appearance.eyeColor||"#27c7ef",.6,0,appearance.eyeColor||"#27c7ef");
  const pupilMat=animeMaterial("#071322");
  const shineMat=new THREE.MeshBasicMaterial({color:"#ffffff"});
  const root=new THREE.Group();world.add(root);
  root.position.set(index===0?-.7:1.0,0,index===0?0:-.45);
  const homePosition=root.position.clone();
  const homeYaw=root.rotation.y;
  const pelvis=new THREE.Group();pelvis.position.y=.92;root.add(pelvis);
  const pelvisMesh=addMesh(pelvis,new THREE.SphereGeometry(.27,18,14),cloth,[0,0,0]);
  const torso=new THREE.Group();torso.position.y=.36;pelvis.add(torso);
  addMesh(torso,new THREE.CapsuleGeometry(.31,.54,6,12),cloth,[0,.28,0]);
  addMesh(torso,new THREE.BoxGeometry(.59,.47,.23),cloth,[0,.30,0]);
  // A vertical luminous seam and belt create readable costume details.
  addMesh(torso,new THREE.BoxGeometry(.035,.67,.247),accent,[0,.24,.125], [0,0,0],false);
  addMesh(torso,new THREE.BoxGeometry(.58,.07,.27),dark,[0,-.03,0]);
  addMesh(torso,new THREE.ConeGeometry(.15,.30,4),accent,[-.12,.63,.11],[.18,0,.35],false);
  addMesh(torso,new THREE.ConeGeometry(.15,.30,4),accent,[.12,.63,.11],[.18,0,-.35],false);
  // Coat tails follow secondary motion.
  const tails=[];
  for(const side of [-1,1]){
    const tail=addMesh(torso,new THREE.BoxGeometry(.20,.70,.07),cloth,[side*.18,-.45,-.12],[side*.10,0,side*.12]);
    tails.push(tail);
  }
  const neck=addMesh(torso,new THREE.CylinderGeometry(.105,.12,.2,12),skin,[0,.65,0]);
  const head=new THREE.Group();head.position.set(0,.88,0);torso.add(head);
  const headMesh=addMesh(head,new THREE.SphereGeometry(.265,28,22),skin,[0,0,0]);headMesh.scale.set(.91,1.12,.86);
  const hairCap=addMesh(head,new THREE.SphereGeometry(.285,24,18,0,Math.PI*2,0,Math.PI*.67),hair,[0,.075,-.018]);
  const hairLocks=[];
  const hairStyle=String(appearance.hairStyle||"layered-spiky").toLowerCase();
  const lockCount=hairStyle.includes("long")?9:7;
  for(let k=0;k<lockCount;k++){
    const x=(k-(lockCount-1)/2)*.073;
    const lock=addMesh(head,new THREE.ConeGeometry(.062,hairStyle.includes("long")?.43:.34,9),hair,[x,.105,.045],[0,0,(k-(lockCount-1)/2)*.12]);
    lock.scale.set(1,1,hairStyle.includes("long")?1.15:.82);hairLocks.push(lock);
  }
  // Side locks and ears give the silhouette depth in profile shots.
  for(const side of [-1,1]){
    const sideLock=addMesh(head,new THREE.ConeGeometry(.055,.34,8),hair,[side*.225,-.02,-.005],[0,0,-side*.22]);hairLocks.push(sideLock);
    addMesh(head,new THREE.SphereGeometry(.055,12,10),skin,[side*.245,-.02,0]);
  }
  const eyes=[],eyeSclera=[],eyePupils=[],eyeHighlights=[];
  for(const side of [-1,1]){
    const sclera=addMesh(head,new THREE.SphereGeometry(.071,16,12),eyeWhite,[side*.102,.006,.222]);sclera.scale.set(1.02,1.22,.42);eyeSclera.push(sclera);
    const iris=addMesh(head,new THREE.SphereGeometry(.047,16,12),eyeMat,[side*.102,.004,.249]);iris.scale.set(.86,1.13,.42);eyes.push(iris);
    const pupil=addMesh(head,new THREE.SphereGeometry(.022,12,10),pupilMat,[side*.102,.002,.263]);eyePupils.push(pupil);
    const highlight=addMesh(head,new THREE.SphereGeometry(.013,10,8),shineMat,[side*.087,.025,.274], [0,0,0],false);eyeHighlights.push(highlight);
  }
  const brows=[];
  for(const side of [-1,1]){
    const brow=addMesh(head,new THREE.BoxGeometry(.112,.026,.026),hair,[side*.102,.102,.22],[0,0,side*-.08]);brows.push(brow);
    addMesh(head,new THREE.ConeGeometry(.022,.09,7),skin,[side*.035,-.075,.231],[Math.PI/2,0,0],false);
  }
  const nose=addMesh(head,new THREE.SphereGeometry(.018,8,8),skin,[0,-.055,.246]);nose.scale.set(.7,.8,.55);
  const mouth=addMesh(head,new THREE.SphereGeometry(.050,14,10),dark,[0,-.128,.228]);mouth.scale.set(1,.08,.33);
  const jaw=addMesh(head,new THREE.SphereGeometry(.093,14,10),skin,[0,-.155,.18]);jaw.scale.set(.95,.34,.47);
  const shoulders=[];
  for(const side of [-1,1]){
    const sh=new THREE.Group();sh.position.set(side*.36,.56,0);torso.add(sh);
    const upper=segment(sh,.095,.43,cloth,-.20);
    addMesh(sh,new THREE.SphereGeometry(.10,12,10),cloth,[0,-.43,0]);
    const pauldron=addMesh(sh,new THREE.SphereGeometry(.135,12,10),accent,[side*.015,-.035,.015]);pauldron.scale.set(1.24,.62,1.0);
    const fore= new THREE.Group();fore.position.y=-.43;sh.add(fore);
    addMesh(fore,new THREE.CapsuleGeometry(.075,.31,4,8),cloth,[0,-.20,0]);
    addMesh(fore,new THREE.SphereGeometry(.075,10,8),skin,[0,-.42,.01]);
    addMesh(fore,new THREE.BoxGeometry(.14,.12,.10),dark,[0,-.47,.02]);
    addMesh(fore,new THREE.SphereGeometry(.085,10,8),skin,[0,-.50,.04]);
    let weaponGroup=null,slashTrail=null;
    if(side>0 && character.weapon){
      weaponGroup=new THREE.Group();weaponGroup.position.set(0,-.55,.11);fore.add(weaponGroup);
      const metal=animeMaterial(character.weapon.material==='crimson-energy-steel'?'#ff6886':'#9bdcff',.28,.75,character.weapon.material==='crimson-energy-steel'?'#ff315d':'#38bfff');
      const grip=animeMaterial('#30263a',.72,0);
      addMesh(weaponGroup,new THREE.CylinderGeometry(.025,.032,.24,8),grip,[0,-.015,0],[0,0,0],false);
      addMesh(weaponGroup,new THREE.BoxGeometry(.25,.045,.075),metal,[0,.12,0],[0,0,0],false);
      addMesh(weaponGroup,new THREE.BoxGeometry(.072,.83,.025),metal,[0,.58,0],[0,0,0],false);
      addMesh(weaponGroup,new THREE.ConeGeometry(.052,.16,4),metal,[0,1.07,0],[0,0,Math.PI/4],false);
      addMesh(weaponGroup,new THREE.SphereGeometry(.052,8,8),metal,[0,-.14,0],[0,0,0],false);
      slashTrail=new THREE.Mesh(new THREE.TorusGeometry(.62,.022,6,40,Math.PI*1.22),new THREE.MeshBasicMaterial({color:character.weapon.material==='crimson-energy-steel'?'#ff5c8b':'#86e8ff',transparent:true,opacity:.0,depthWrite:false}));
      slashTrail.position.set(0,.42,-.02);slashTrail.rotation.set(0,0,-.58);slashTrail.visible=false;weaponGroup.add(slashTrail);
    }
    shoulders.push({group:sh,upper,forearm:fore,weapon:weaponGroup,slashTrail});
  }
  const legs=[];
  for(const side of [-1,1]){
    const hip=new THREE.Group();hip.position.set(side*.17,-.02,0);pelvis.add(hip);
    addMesh(hip,new THREE.CapsuleGeometry(.115,.35,4,8),cloth,[0,-.24,0]);
    addMesh(hip,new THREE.SphereGeometry(.09,12,10),skin,[0,-.49,0]);
    const shin=new THREE.Group();shin.position.y=-.49;hip.add(shin);
    addMesh(shin,new THREE.CapsuleGeometry(.085,.36,4,8),dark,[0,-.23,0]);
    addMesh(shin,new THREE.BoxGeometry(.17,.10,.32),dark,[0,-.45,.09]);
    legs.push({hip,knee:shin});
  }
  const aura=addMesh(root,new THREE.SphereGeometry(.88,16,12),new THREE.MeshBasicMaterial({color:appearance.accentColor||"#48d9ff",transparent:true,opacity:.045,wireframe:true}),[0,1.3,0], [0,0,0],false);
  aura.visible=false;
  const impactMaterial=new THREE.MeshBasicMaterial({color:appearance.accentColor||"#8eeaff",transparent:true,opacity:0,depthWrite:false,side:THREE.DoubleSide});
  const impactRing=addMesh(root,new THREE.TorusGeometry(.52,.035,7,32),impactMaterial,[0,1.05,.48],[0,0,0],false);impactRing.visible=false;
  const rig={root,homePosition,homeYaw,pelvis,torso,head,headMesh,mouth,jaw,eyes,eyeSclera,eyePupils,eyeHighlights,brows,hairLocks,shoulders,legs,tails,aura,impactRing,impactMaterial,character,model:null,mixer:null,actions:{},activeAction:null};
  return rig;
}

function setAnimationClip(rig,actionName,dt){
  if(!rig.mixer)return false;
  const clips=rig.model?.animations||[];
  const aliases={walk:["walk","walking","locomotion"],run:["run","running","sprint"],idle:["idle","stand","breath"],turn:["turn","rotate"],reach:["reach","raise"],jab:["jab","punch"],cross:["cross","punch"],hook:["hook"],uppercut:["uppercut"],kick:["kick"],block:["block","guard"],dodge:["dodge","evade"],slash:["slash","sword"]};
  const wanted=(aliases[actionName]||[actionName]).map(x=>x.toLowerCase());
  const vrmAction=rig.vrmActions?.[actionName];
  if(vrmAction){if(rig.activeAction!==vrmAction){vrmAction.reset().fadeIn(.12).play();if(rig.activeAction)rig.activeAction.fadeOut(.12);rig.activeAction=vrmAction;}rig.mixer.setTime(Math.max(0,dt));return true;}
  const clip=clips.find(c=>wanted.some(w=>c.name.toLowerCase().includes(w)));
  if(!clip)return false;
  let act=rig.actions[clip.name];
  if(!act){act=rig.mixer.clipAction(clip);rig.actions[clip.name]=act;}
  if(rig.activeAction!==act){act.reset().fadeIn(.20).play();if(rig.activeAction)rig.activeAction.fadeOut(.20);rig.activeAction=act;}
  rig.mixer.update(dt);return true;
}

async function loadCharacterModels(){
  const loader=new GLTFLoader();
  loader.register(parser=>new VRMLoaderPlugin(parser));
  loader.register(parser=>new VRMAnimationLoaderPlugin(parser));
  for(const rig of avatars){
    const src=rig.character.modelUrl;
    if(!src)continue;
    try{
      const gltf=await loader.loadAsync(src);
      const vrm=gltf.userData?.vrm||null;
      const model=vrm?.scene||gltf.scene;
      model.scale.setScalar(Number(rig.character.appearance?.modelScale||1));
      model.position.y=Number(rig.character.appearance?.modelYOffset||0);
      rig.root.add(model);rig.model=model;rig.model.animations=gltf.animations||[];
      rig.vrm=vrm;
      rig.mixer=new THREE.AnimationMixer(model);
      rig.fallbackVisible=false;
      for(const child of rig.root.children)if(child!==model)child.visible=false;
      model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});
      if(vrm){
        VRMUtils.removeUnnecessaryVertices?.(vrm.scene);
        VRMUtils.removeUnnecessaryJoints?.(vrm.scene);
        rig.vrmBones={};
        const names=['hips','spine','chest','upperChest','neck','head','leftShoulder','leftUpperArm','leftLowerArm','leftHand','rightShoulder','rightUpperArm','rightLowerArm','rightHand','leftUpperLeg','leftLowerLeg','leftFoot','rightUpperLeg','rightLowerLeg','rightFoot'];
        for(const name of names){const bone=vrm.humanoid?.getNormalizedBoneNode(name);if(bone)rig.vrmBones[name]={node:bone,rest:bone.quaternion.clone()};}
        rig.vrmActions={};
        for(const [actionName,motionUrl] of Object.entries(rig.character.motionAssets||{})){
          try{const motionGltf=await loader.loadAsync(motionUrl);const vrma=motionGltf.userData?.vrmAnimations?.[0];if(vrma){const clip=createVRMAnimationClip(vrma,vrm);rig.vrmActions[actionName.toLowerCase()]=rig.mixer.clipAction(clip);}}
          catch(e){console.warn(`VRMA clip unavailable (${actionName}):`,e.message);}
        }
        rig.vrm.update?.(1/ FPS);
      }
      const boneCount = vrm ? Object.keys(rig.vrmBones || {}).length : 0;
      const expressionCount = vrm?.expressionManager?.expressions ? Object.keys(vrm.expressionManager.expressions).length : 0;
      window.runtimeInfo.characters.push({characterId:rig.character.characterId,name:rig.character.name,type:vrm?'vrm':'gltf-rigged',boneCount,expressionCount,animationClips:(gltf.animations||[]).map(a=>a.name),vrmaClips:Object.keys(rig.vrmActions||{})});
      console.info(vrm?`Loaded anime VRM avatar: ${rig.character.name}`:`Loaded rigged GLB/GLTF avatar: ${rig.character.name}`);
    }catch(e){window.runtimeInfo.warnings.push({characterId:rig.character.characterId,error:e.message});console.warn("3D avatar load failed; using procedural placeholder:",src,e.message);}
  }
}

function createForest(parent=world){
  const ground=addMesh(parent,new THREE.PlaneGeometry(220,220),material("#263d39",1),[0,-.12,0],[-Math.PI/2,0,0],false);
  const trunkMat=material("#4b3d32"),leafMats=["#28483f","#365a4b","#456c55"].map(c=>material(c));
  for(let i=0;i<50;i++){
    const x=((i*37)%31)-15,z=-3-(i*19)%45;
    const h=2.2+(i*13%20)/10;
    addMesh(parent,new THREE.CylinderGeometry(.09,.16,h,7),trunkMat,[x,h/2,z]);
    addMesh(parent,new THREE.ConeGeometry(.7+(i%4)*.12,h*.72,7),leafMats[i%3],[x,h*.82,z]);
  }
  const mountainMat=material("#536879");
  for(let i=0;i<7;i++){
    addMesh(parent,new THREE.ConeGeometry(2.2+(i%3),4+(i%4),7),mountainMat,[-17+i*5,2,-35-(i%2)*5]);
  }
}
function createCity(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#111b32"),[0,-.12,0],[-Math.PI/2,0,0],false);
  const buildingMat=material("#1d2d49",.5,.15),windowMat=material("#8bd6f6",.28,.2,"#1b8bc4");
  for(let i=0;i<26;i++){
    const x=((i*7)%30)-15,z=-8-(i*11)%40,w=1.2+(i%4)*.4,h=4+(i*7%13);
    addMesh(parent,new THREE.BoxGeometry(w,h,w),buildingMat,[x,h/2,z]);
    for(let y=1;y<h-1;y+=1.15)for(let xx=-w/2+.2;xx<w/2-.1;xx+=.48)
      addMesh(parent,new THREE.BoxGeometry(.16,.24,.025),windowMat,[x+xx,y,z+w/2+.016], [0,0,0],false);
  }
}
function createFantasy(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#394f61"),[0,-.15,0],[-Math.PI/2,0,0],false);
  const islandMat=material("#56766f"),rock=material("#394a5e");
  for(let i=0;i<6;i++){
    const x=-13+i*5,z=-23-(i%2)*4,y=4+(i%3)*2;
    addMesh(parent,new THREE.SphereGeometry(2.1,12,10),islandMat,[x,y,z]);
    addMesh(parent,new THREE.ConeGeometry(1.8,3,7),rock,[x,y-2.0,z]);
    for(let k=0;k<3;k++)addMesh(parent,new THREE.ConeGeometry(.35,.8,6),material("#779d79"),[x+(k-1)*.5,y+1.8,z]);
  }
  const cloud=material("#d0dced",1,0);
  for(let i=0;i<8;i++)addMesh(parent,new THREE.SphereGeometry(1.4+(i%3)*.35,10,8),cloud,[-18+i*5,7+(i%3),-35-(i%2)*2]);
}
function createDesert(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#b58b55",1),[0,-.14,0],[-Math.PI/2,0,0],false);
  const sand=material("#d7ad70",1),rock=material("#70533f");
  for(let i=0;i<14;i++){
    const x=((i*17)%34)-17,z=-7-(i*13)%46;
    addMesh(parent,new THREE.SphereGeometry(2.0+(i%3)*.6,12,8),sand,[x,-.55+(i%2)*.12,z]).scale.set(1.8,.40,1.0);
  }
  for(let i=0;i<4;i++)addMesh(parent,new THREE.ConeGeometry(2.5+i*.3,4+i*.5,4),rock,[-15+i*10,1.9,-35-(i%2)*3],[0,Math.PI/4,0]);
}
function createSnow(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#dbe7f2",.98),[0,-.14,0],[-Math.PI/2,0,0],false);
  const snow=material("#e9f4ff"),ice=material("#7caccb",.45,.12),pine=material("#244958");
  for(let i=0;i<9;i++)addMesh(parent,new THREE.ConeGeometry(2.5+(i%3),5+(i%4),7),ice,[-20+i*5,2,-36-(i%2)*6]);
  for(let i=0;i<23;i++){const x=((i*13)%30)-15,z=-3-(i*17)%35,h=2+(i%4)*.45;addMesh(parent,new THREE.CylinderGeometry(.08,.14,h*.25,7),rock,[x,h*.12,z]);addMesh(parent,new THREE.ConeGeometry(.7,h*.72,7),pine,[x,h*.58,z]);addMesh(parent,new THREE.ConeGeometry(.52,h*.58,7),snow,[x,h*.83,z]);}
}
function createDojo(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#684934",.82),[0,-.14,0],[-Math.PI/2,0,0],false);
  const wood=material("#553525"),red=material("#8e283b"),paper=material("#f1dcb1");
  for(let i=0;i<3;i++){const z=-8-i*10;for(const x of [-5,5])addMesh(parent,new THREE.CylinderGeometry(.18,.22,4.5,10),wood,[x,2.25,z]);addMesh(parent,new THREE.BoxGeometry(11,.3,.6),red,[0,4.5,z]);addMesh(parent,new THREE.BoxGeometry(9,.22,.5),wood,[0,4.8,z]);}
  for(const x of [-8,8]){addMesh(parent,new THREE.BoxGeometry(.7,3.5,.7),wood,[x,1.75,-19]);addMesh(parent,new THREE.BoxGeometry(1.2,.8,.25),paper,[x,3.8,-18.6]);}
}
function createSpace(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#090d25",.8),[0,-.2,0],[-Math.PI/2,0,0],false);
  const planet=addMesh(parent,new THREE.SphereGeometry(4.0,24,18),material("#405a9e",.45,.2),[9,10,-35]);
  const ring=addMesh(parent,new THREE.TorusGeometry(5.4,.11,10,72),material("#91c6e9",.3,.4),[9,10,-35],[.45,.1,.2]);
  for(let i=0;i<6;i++)addMesh(parent,new THREE.SphereGeometry(.7+(i%2)*.4,12,10),material(i%2?"#7b6ca7":"#496d9d"),[-15+i*6,3+(i%3)*3,-28-(i%2)*10]);
}

function createMedieval(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#665b50",.95),[0,-.14,0],[-Math.PI/2,0,0],false);
  const stone=material("#85796f"),darkStone=material("#4f4a4a"),roof=material("#743d45"),gold=material("#d5ae68",.55,.25);
  addMesh(parent,new THREE.BoxGeometry(17,6,2.8),stone,[0,3,-27]);
  for(const x of [-7.2,7.2]){
    addMesh(parent,new THREE.CylinderGeometry(1.9,2.2,10,8),darkStone,[x,5,-28]);
    addMesh(parent,new THREE.ConeGeometry(2.0,3.5,8),roof,[x,11.7,-28]);
    addMesh(parent,new THREE.BoxGeometry(.18,3.8,.18),gold,[x,13.5,-28], [0,0,0],false);
  }
  for(let i=0;i<7;i++)addMesh(parent,new THREE.BoxGeometry(.75,1.2,.12),material("#e4c98d"),[-5.5+i*1.8,3.6,-25.45]);
  for(const side of [-1,1])for(let i=0;i<3;i++)addMesh(parent,new THREE.CylinderGeometry(.16,.20,4.2,8),darkStone,[side*(10+i*3),2.1,-12-i*7]);
}
function createUnderwater(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#164d63",.9),[0,-.14,0],[-Math.PI/2,0,0],false);
  const coral=["#ec7b85","#e5b36d","#66c8b8"].map(c=>material(c));
  const rock=material("#2b6674"),sand=material("#c0b18b");
  for(let i=0;i<12;i++){
    const x=((i*17)%30)-15,z=-5-(i*11)%40;
    addMesh(parent,new THREE.SphereGeometry(1.0+(i%3)*.38,10,8),rock,[x,-.1,z]).scale.set(1.3,.55,1.0);
    for(let k=0;k<3;k++){const h=1.0+((i+k)%4)*.35;addMesh(parent,new THREE.CylinderGeometry(.08,.15,h,7),coral[(i+k)%coral.length],[x+(k-1)*.45,.5+h*.35,z]);}
  }
  for(let i=0;i<26;i++){
    const x=((i*23)%38)-19,z=-3-(i*7)%45,h=1.8+(i%5)*.42;
    const kelp=addMesh(parent,new THREE.ConeGeometry(.11,h,6),material("#2f8a77"),[x,h*.46,z],[0,0,((i%3)-1)*.12]);
    kelp.userData.kelpSeed=i;
  }
  const rayMat=new THREE.MeshBasicMaterial({color:"#8ce6f3",transparent:true,opacity:.08,side:THREE.DoubleSide,depthWrite:false});
  for(let i=0;i<5;i++)addMesh(parent,new THREE.PlaneGeometry(1.2,16),rayMat,[-12+i*6,5,-18-i*3],[.2,0,-.14+i*.06],false);
}
function createVolcano(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#241f25",1),[0,-.14,0],[-Math.PI/2,0,0],false);
  const rock=material("#4a3a3a"),lava=new THREE.MeshBasicMaterial({color:"#ff6a24",transparent:true,opacity:.9});
  for(let i=0;i<7;i++){
    const x=-17+i*5.5,z=-28-(i%2)*11,h=7+(i%3)*2.2;
    addMesh(parent,new THREE.ConeGeometry(3.2+(i%2),h,7),rock,[x,h*.45,z]);
    addMesh(parent,new THREE.ConeGeometry(.72,.25,8),lava,[x,h*.91,z]);
  }
  for(let i=0;i<5;i++)addMesh(parent,new THREE.BoxGeometry(.28,.035,5+i*.6),lava,[-12+i*6,.02,-10-i*4],[0,0,(i%2?-.3:.25)],false);
}
function createAlien(parent=world){
  addMesh(parent,new THREE.PlaneGeometry(220,220),material("#26283f",.95),[0,-.14,0],[-Math.PI/2,0,0],false);
  const ground=material("#514d70"),crystal=material("#8f74de",.28,.2,"#6446ca");
  for(let i=0;i<15;i++){const x=((i*19)%36)-18,z=-5-(i*13)%42,h=2+(i%5)*.75;addMesh(parent,new THREE.ConeGeometry(.5+(i%3)*.25,h,6),crystal,[x,h*.5,z],[0,i*.3,(i%2?-.15:.12)]);}
  for(let i=0;i<5;i++)addMesh(parent,new THREE.SphereGeometry(1.2+(i%2)*.5,12,10),ground,[-13+i*6,1,-30-(i%2)*6]).scale.set(1.8,.55,1.1);
}

function worldType(label){
  const s=String(label||"").toLowerCase();
  if(/underwater|bawah laut|samudra|ocean|laut dalam|submarine/.test(s))return "underwater";
  if(/volcano|gunung berapi|vulkanik|lava|magma/.test(s))return "volcano";
  if(/medieval|abad pertengahan|kastil|castle|knight|kerajaan klasik/.test(s))return "medieval";
  if(/alien|planet asing|exoplanet|extraterrestrial/.test(s))return "alien";
  if(/space|angkasa|orbit|planet|galaxy|ruang angkasa/.test(s))return "space";
  if(/desert|gurun|padang pasir|dune/.test(s))return "desert";
  if(/snow|salju|ice|frozen|glacier|bersalju/.test(s))return "snow";
  if(/dojo|samurai|ninja|temple|kuil|japanese|jepang/.test(s))return "dojo";
  if(/city|kota|urban|cyber|street|jalan|neon|futur/.test(s))return "city";
  if(/aetheria|fantasy|floating|kingdom|kerajaan|island|pulau|portal/.test(s))return "fantasy";
  return "forest";
}
const WORLD_BUILDERS={forest:createForest,city:createCity,fantasy:createFantasy,desert:createDesert,snow:createSnow,dojo:createDojo,space:createSpace,medieval:createMedieval,underwater:createUnderwater,volcano:createVolcano,alien:createAlien};
function createPortal(){
  const ringMat=new THREE.MeshStandardMaterial({color:"#7bdcff",emissive:"#27aaff",emissiveIntensity:2.8,metalness:.3,roughness:.2});
  portal=new THREE.Group();portal.position.set(2.3,1.55,-2.8);world.add(portal);
  const ring=addMesh(portal,new THREE.TorusGeometry(1.20,.075,16,80),ringMat,[0,0,0],[0,0,0]);
  ring.scale.y=1.55;
  portalCore=addMesh(portal,new THREE.CircleGeometry(1.12,48),new THREE.MeshBasicMaterial({color:"#397edb",transparent:true,opacity:.20,side:THREE.DoubleSide}),[0,0,0],[0,0,0],false);
  portalCore.scale.y=1.55;
  const inner=addMesh(portal,new THREE.TorusGeometry(.92,.025,8,64),new THREE.MeshBasicMaterial({color:"#b5f4ff"}));
  inner.scale.y=1.55;
  const count=240;const positions=new Float32Array(count*3);
  for(let i=0;i<count;i++){const a=random()*Math.PI*2,r=.9+random()*.7;positions[i*3]=Math.cos(a)*r;positions[i*3+1]=Math.sin(a)*r*1.5;positions[i*3+2]=(random()-.5)*.18;}
  const geo=new THREE.BufferGeometry();geo.setAttribute("position",new THREE.BufferAttribute(positions,3));
  portalParticles=new THREE.Points(geo,new THREE.PointsMaterial({color:"#83e9ff",size:.035,transparent:true,opacity:.8}));
  portal.add(portalParticles);
}
function buildWorld(){
  scene=new THREE.Scene();scene.background=new THREE.Color("#101d32");scene.fog=new THREE.FogExp2("#172a40",.018);
  world=new THREE.Group();scene.add(world);
  const hemi=new THREE.HemisphereLight("#c7dfff","#24332f",2.0);scene.add(hemi);
  const key=new THREE.DirectionalLight("#ffebcf",3.2);key.position.set(-5,10,7);key.castShadow=true;key.shadow.mapSize.set(1024,1024);scene.add(key);
  const rim=new THREE.DirectionalLight("#50bdff",1.3);rim.position.set(5,5,-5);scene.add(rim);
  dynamicLights.push(hemi,key,rim);
  const text=((project.worldBible?.setting||"")+" "+(project.creativeBrief||"")).toLowerCase();
  // Build only the worlds required by this project; one prompt can still switch between multiple sets.
  const sceneLabels=(project.scenes||[]).map(sc=>`${sc.title||""} ${sc.location||""} ${sc.atmosphere||""}`);
  if(!sceneLabels.length)sceneLabels.push(text);
  const wantedWorlds=[...new Set(sceneLabels.map(worldType))];
  if(!wantedWorlds.length)wantedWorlds.push(worldType(text));
  environmentGroups={};
  for(const type of wantedWorlds){const group=new THREE.Group();environmentGroups[type]=group;world.add(group);WORLD_BUILDERS[type](group);}
  Object.entries(environmentGroups).forEach(([type,group])=>{group.visible=type===worldType(text)||type===wantedWorlds[0];});
  createPortal();
  const stars=[];
  for(let i=0;i<300;i++)stars.push((random()-.5)*100,random()*35-5,-20-random()*65);
  const sg=new THREE.BufferGeometry();sg.setAttribute("position",new THREE.Float32BufferAttribute(stars,3));
  const starField=new THREE.Points(sg,new THREE.PointsMaterial({color:"#d5e9ff",size:.055,transparent:true,opacity:.55}));scene.add(starField);
  camera=new THREE.PerspectiveCamera(40,W/H,.05,500);camera.position.set(4.5,2.4,10);camera.lookAt(0,1,0);
}

function activeSceneShot(t){
  const ms=motionPlan.scenes||[];
  let found=null;
  for(const sc of ms){
    for(const sh of (sc.shots||[])){
      const st=Number(sh.startSeconds??0),en=st+Number(sh.durationSeconds??0);
      if(t>=st && (t<en || (t>=en && t>=DURATION-.001)))found={scene:sc,shot:sh,local:t-st};
    }
  }
  if(found)return found;
  // Fallback to project storyboard if no motion plan was supplied.
  let cursor=0;
  for(const sc of (project.scenes||[])){
    const d=(sc.shots||[]).reduce((n,x)=>n+Number(x.durationSeconds||0),0);
    if(t<cursor+d)return {scene:sc,shot:(sc.shots||[])[0]||{},local:t-cursor};
    cursor+=d;
  }
  return {scene:project.scenes?.at(-1)||{},shot:{},local:0};
}
function cameraAt(keys,t,shot,scene){
  return CinematicCamera.sampleCinematicCamera(keys,t,shot,scene);
}
function activePhase(actor,t,shot){
  const phases=actor.actionPhases||[];
  if(!phases.length)return {phase:"action",progress:clamp((t-Number(shot.startSeconds||0))/Math.max(.01,Number(shot.durationSeconds||1)),0,1)};
  const phase=phases.find(p=>t>=Number(p.start)&&t<=Number(p.end))||phases.at(-1);
  return {phase:phase.phase,progress:clamp((t-Number(phase.start))/Math.max(.001,Number(phase.end)-Number(phase.start)),0,1)};
}
function expressionAt(actor,t){
  const ks=actor.facialPerformance||[];
  if(!ks.length)return {expression:"neutral",intensity:.2};
  const before=ks.filter(k=>Number(k.time)<=t).at(-1)||ks[0];
  const after=ks.find(k=>Number(k.time)>t);
  if(!after)return {expression:before.expression,intensity:Number(before.intensity||.4)};
  const u=clamp((t-Number(before.time))/Math.max(.001,Number(after.time)-Number(before.time)),0,1);
  return {expression:u<.55?before.expression:after.expression,intensity:lerp(Number(before.intensity||0),Number(after.intensity||0),smooth(u))};
}
function blendKeyValue(a,b,u){
  if(typeof a==="number"&&typeof b==="number")return lerp(a,b,u);
  if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length)return a.map((v,i)=>blendKeyValue(v,b[i],u));
  return u<.5?a:b;
}
function sampleKeyframes(keys,t){
  if(!Array.isArray(keys)||!keys.length)return null;
  const sorted=[...keys].sort((a,b)=>Number(a.time)-Number(b.time));
  if(t<=Number(sorted[0].time))return sorted[0];
  if(t>=Number(sorted.at(-1).time))return sorted.at(-1);
  for(let i=0;i<sorted.length-1;i++){
    const a=sorted[i],b=sorted[i+1];
    if(t>=Number(a.time)&&t<=Number(b.time)){
      const u=smooth((t-Number(a.time))/Math.max(.001,Number(b.time)-Number(a.time)));
      const out={time:t};
      for(const key of new Set([...Object.keys(a),...Object.keys(b)])){
        if(key==="time")continue;
        if(a[key]===undefined)out[key]=b[key];
        else if(b[key]===undefined)out[key]=a[key];
        else out[key]=blendKeyValue(a[key],b[key],u);
      }
      return out;
    }
  }
  return sorted.at(-1);
}
function motionTravelAt(characterId,t){
  let distance=0;
  for(const sceneDef of (motionPlan.scenes||[])){
    for(const sh of (sceneDef.shots||[])){
      const st=Number(sh.startSeconds||0),dur=Number(sh.durationSeconds||0),en=st+dur;
      if(t<=st)continue;
      const actor=(sh.actors||[]).find(a=>a.characterId===characterId);
      if(!actor)continue;
      const action=String(actor.action||"idle").toLowerCase();
      if(action!=="walk"&&action!=="run")continue;
      const actionPhase=(actor.actionPhases||[]).find(p=>p.phase==="action");
      const a0=actionPhase?Number(actionPhase.start):st;
      const a1=actionPhase?Number(actionPhase.end):en;
      const activeEnd=Math.min(t,a1,en);
      if(activeEnd<=a0)continue;
      const activeSeconds=Math.max(0,activeEnd-a0);
      const speed=action==="run"?1.55:.82;
      const direction=/right to left|kanan ke kiri|ke kiri|left/i.test(String(actor.blocking||""))?-1:1;
      distance+=direction*activeSeconds*speed*.12;
    }
  }
  return Math.max(-2.6,Math.min(2.6,distance));
}


const combatAliases={
  'punch':'cross','attack':'cross','jab':'jab','cross':'cross','hook':'hook','uppercut':'uppercut',
  'kick':'kick','roundhouse':'roundhouse','sweep':'sweep','jump_attack':'jump_attack','sword_slash':'slash','swordslash':'slash','slash':'slash','sword_thrust':'thrust','thrust':'thrust',
  'guard':'guard','block':'block','dodge':'dodge','parry':'parry','hit_react':'hit_react','hit-react':'hit_react','knockback':'knockback','fall':'fall','get_up':'get_up','get-up':'get_up','dash':'dash','teleport':'teleport','spin':'spin','slam':'slam'
};
function vrmBone(rig,name){return rig.vrmBones?.[name]?.node||null;}
function applyBoneDeltas(rig,deltas,additiveToCurrent=false){
  for(const [name,entry] of Object.entries(rig.vrmBones||{})){
    const v=deltas[name]||[0,0,0];
    const delta=new THREE.Quaternion().setFromEuler(new THREE.Euler(Number(v[0]||0),Number(v[1]||0),Number(v[2]||0),'XYZ'));
    const base=additiveToCurrent?entry.node.quaternion.clone():entry.rest;
    entry.node.quaternion.copy(base).multiply(delta);
  }
}
function addPose(d,name,x=0,y=0,z=0){if(!d[name])d[name]=[0,0,0];d[name][0]+=x;d[name][1]+=y;d[name][2]+=z;}
function combatBeatAt(actor,t,shot){
  const beats=Array.isArray(actor.combatBeats)?actor.combatBeats:[];
  let active=null;
  for(const b of beats){const start=Number(b.startSeconds??b.time??shot.startSeconds??0),duration=Math.max(.08,Number(b.durationSeconds??.62));if(t>=start&&t<=start+duration)active={...b,startSeconds:start,durationSeconds:duration,progress:clamp((t-start)/duration)};}
  if(active)return active;
  const action=combatAliases[String(actor.action||'').toLowerCase()];
  if(action){const phases=actor.actionPhases||[];const p0=phases.find(p=>p.phase==='action');const start=Number(p0?.start??shot.startSeconds??0),end=Number(p0?.end??(start+Number(shot.durationSeconds||1)));if(t>=start&&t<=end)return {move:action,startSeconds:start,durationSeconds:Math.max(.08,end-start),progress:clamp((t-start)/Math.max(.08,end-start))};}
  return null;
}
function combatPose(d,beat){
  const move=combatAliases[String(beat.move||beat.action||'').toLowerCase()]||String(beat.move||'').toLowerCase();
  const e=Motion.attackEnvelope(beat.progress??0),a=e.anticipation,s=e.strike,o=e.overshoot,r=e.recovery;
  const hand=String(beat.hand||'right').toLowerCase()==='left'?'left':'right';
  const arm=hand==='left'?'left':'right',other=arm==='left'?'right':'left';
  const sign=arm==='left'?-1:1;
  if(move==='jab'){
    addPose(d,`${arm}UpperArm`,.04*s,-.12*sign*s,-1.12*s+.35*a);
    addPose(d,`${arm}LowerArm`,0,0,-.22*s+.24*a);
    addPose(d,'spine',-.05*s,sign*.05*s,0);addPose(d,'hips',0,sign*.07*s,0);
  }else if(move==='cross'){
    addPose(d,`${arm}UpperArm`,.05*s,-.26*sign*s,-1.28*s+.46*a);
    addPose(d,`${arm}LowerArm`,-.05*s,0,-.36*s+.35*a);
    addPose(d,'spine',-.16*s,sign*.40*s,0);addPose(d,'chest',-.10*s,sign*.24*s,0);addPose(d,'hips',.04*s,sign*.18*s,0);
  }else if(move==='hook'){
    addPose(d,`${arm}UpperArm`,-.08*s,sign*.46*s,-1.18*s+.5*a);
    addPose(d,`${arm}LowerArm`,-.10*s,sign*.20*s,-.82*s);
    addPose(d,'spine',-.05*s,sign*.55*s,0);addPose(d,'chest',0,sign*.35*s,0);addPose(d,'hips',0,sign*.25*s,0);
  }else if(move==='uppercut'){
    addPose(d,`${arm}UpperArm`,-.82*s,sign*.12*s,-.75*s+.44*a);
    addPose(d,`${arm}LowerArm`,-.42*s,0,-.25*s);
    addPose(d,'spine',.22*s,-sign*.12*s,0);addPose(d,'chest',.18*s,0,0);addPose(d,'hips',-.08*s,0,0);
  }else if(move==='kick'||move==='roundhouse'||move==='sweep'||move==='jump_attack'){
    const leg=String(beat.leg||'right').toLowerCase()==='left'?'left':'right';
    addPose(d,`${leg}UpperLeg`,move==='sweep'?.85*s:-.88*s,move==='roundhouse'?.22*s:0,move==='roundhouse'?-.55*s:0);
    addPose(d,`${leg}LowerLeg`,move==='sweep'?-.95*s:1.0*s,0,0);
    addPose(d,'spine',move==='jump_attack'?.22*s:-.16*s,move==='roundhouse'?.32*s:0,move==='roundhouse'?.20*s:0);
    addPose(d,`${other}UpperArm`,.08*s,0,sign*.38*s);addPose(d,`${arm}UpperArm`,-.20*s,0,-.72*s);
    addPose(d,'hips',.08*s,move==='roundhouse'?.46*s:0,0);
  }else if(move==='guard'||move==='block'){
    for(const side of ['left','right']){addPose(d,`${side}UpperArm`,-.65,0,side==='left'?.68:-.68);addPose(d,`${side}LowerArm`,-.82,0,side==='left'?.18:-.18);}
    addPose(d,'spine',.10,0,0);addPose(d,'hips',-.03,0,0);
  }else if(move==='dodge'){
    addPose(d,'hips',.0,0,sign*.28*s);addPose(d,'spine',.22*s,sign*.05*s,sign*.48*s);addPose(d,'head',-.12*s,0,-sign*.16*s);
    addPose(d,'leftUpperLeg',.22*s,0,0);addPose(d,'rightUpperLeg',-.16*s,0,0);
  }else if(move==='parry'){
    addPose(d,`${arm}UpperArm`,-.45*s,-.12*sign*s,-1.25*s);addPose(d,`${arm}LowerArm`,-.18*s,0,-.56*s);addPose(d,'spine',-.08*s,sign*.20*s,0);
  }else if(move==='slash'||move==='thrust'){
    addPose(d,`${arm}UpperArm`,move==='thrust'?.05*s:-.42*s,move==='thrust'?-.25*sign*s:sign*.48*s,move==='thrust'?-1.30*s:-1.12*s+.35*a);
    addPose(d,`${arm}LowerArm`,-.12*s,0,move==='thrust'?.08:-.68*s);addPose(d,'spine',-.16*s,sign*.45*s,0);addPose(d,'hips',.04*s,sign*.26*s,0);
  }else if(move==='hit_react'||move==='knockback'){
    addPose(d,'spine',-.34*s,sign*.22*s,sign*.32*s);addPose(d,'head',-.16*s,-sign*.12*s,sign*.18*s);
    addPose(d,'leftUpperArm',-.48*s,0,.50*s);addPose(d,'rightUpperArm',-.48*s,0,-.50*s);
    addPose(d,'hips',move==='knockback'?-.20*s:0,-sign*.15*s,0);
  }else if(move==='fall'){
    addPose(d,'spine',-.95*s,sign*.20*s,sign*.28*s);addPose(d,'head',-.28*s,0,sign*.22*s);
    addPose(d,'leftUpperArm',-.72*s,0,.62*s);addPose(d,'rightUpperArm',-.72*s,0,-.62*s);
    addPose(d,'leftUpperLeg',.40*s,0,0);addPose(d,'rightUpperLeg',-.36*s,0,0);addPose(d,'hips',-.42*s,0,0);
  }else if(move==='get_up'){
    const rise=Motion.smootherstep(Number(beat.progress||0));
    addPose(d,'spine',lerp(-.75,0,rise),0,0);addPose(d,'hips',lerp(-.38,0,rise),0,0);
    addPose(d,'leftUpperArm',lerp(-.85,-.10,rise),0,.25*(1-rise));addPose(d,'rightUpperArm',lerp(-.85,-.10,rise),0,-.25*(1-rise));
    addPose(d,'leftUpperLeg',lerp(.55,0,rise),0,0);addPose(d,'rightUpperLeg',lerp(-.45,0,rise),0,0);
  }else if(move==='dash'||move==='teleport'){
    addPose(d,'spine',.28*s,sign*.12*s,0);addPose(d,'head',-.12*s,0,0);
    addPose(d,'leftUpperArm',-.82*s,0,.3*s);addPose(d,'rightUpperArm',-.82*s,0,-.3*s);
    addPose(d,'leftUpperLeg',-.72*s,0,0);addPose(d,'rightUpperLeg',-.28*s,0,0);
  }else if(move==='spin'){
    addPose(d,'spine',-.08*s,sign*1.05*s,.12*s);addPose(d,'hips',0,sign*.82*s,0);
    addPose(d,'leftUpperArm',-.32*s,0,.85*s);addPose(d,'rightUpperArm',-.32*s,0,-.85*s);
  }else if(move==='slam'){
    addPose(d,'spine',.65*s,0,0);addPose(d,'chest',.36*s,0,0);addPose(d,'hips',-.30*s,0,0);
    addPose(d,`${arm}UpperArm`,-.9*s,0,-.8*s);addPose(d,`${arm}LowerArm`,-.65*s,0,-.25*s);
  }
  // Recoil and recovery are deliberately smooth and deterministic.
  const settle=Math.sin((beat.progress||0)*Math.PI*2)*.045*(1-r);
  addPose(d,'chest',settle,0,settle*.45);
  return move;
}
function setVrmFace(rig,actor,t,voiceFrame,visemeEvent){
  const em=rig.vrm?.expressionManager;if(!em)return;
  const names=['aa','ih','ou','ee','oh','happy','angry','sad','relaxed','surprised','blink','blinkLeft','blinkRight'];
  for(const name of names)em.setValue(name,0);
  const id=rig.character.characterId;
  const fallbackSpeaker=project.audio?.voiceoverCharacterId||(project.characters?.length===1?id:"");
  const speakerActive=PhonemeViseme.eventBelongsToCharacter(visemeEvent,id,voiceFrame?.activeSpeakers,fallbackSpeaker,project.characters?.length||avatars.length);
  const v=speakerActive?(visemeEvent?.viseme||voiceFrame?.viseme||'REST'):'REST';
  const amplitude=speakerActive?clamp(Number(voiceFrame?.mouthOpen??.5),0,1):0;
  const mapped=PhonemeViseme.applyViseme(em,v,amplitude);
  const shapeWeight=PhonemeViseme.VISEME_OPENNESS[v]??.5;
  // Only use the jaw-envelope fallback when no phoneme-specific cue exists.
  if(speakerActive&&!mapped?.active&&shapeWeight>0&&v==='REST')em.setValue('aa',amplitude*shapeWeight*.45);
  const face=expressionAt(actor,t),exp=String(face.expression||'').toLowerCase(),strength=clamp(Number(face.intensity||.2));
  if(/happy|senyum|takjub|bahagia|smile|joy/.test(exp))em.setValue('happy',strength);
  if(/angry|marah|rage|tegas|furious/.test(exp))em.setValue('angry',strength);
  if(/sad|sedih|grief|cry/.test(exp))em.setValue('sad',strength);
  if(/surpris|terkejut|tercengang|shock/.test(exp))em.setValue('surprised',strength);
  if(/relax|tenang|neutral|calm/.test(exp))em.setValue('relaxed',strength*.25);
  const seed=id.length*.37;
  const blinkPhase=(t+seed)%3.2;
  const blink=blinkPhase<.08?Motion.smootherstep(blinkPhase/.04)*(1-Motion.smootherstep((blinkPhase-.04)/.04)):0;
  em.setValue('blink',clamp(blink));
}
function selectVrmAction(rig,actionName,t,shotStart){
  if(!rig.mixer)return false;
  const key=String(actionName||'idle').toLowerCase().replace(/[ -]/g,'_');
  const aliases={walk:['walk','walking','locomotion'],run:['run','running','sprint'],idle:['idle','stand','breath'],jab:['jab','punch'],cross:['cross','punch'],hook:['hook'],uppercut:['uppercut'],kick:['kick'],roundhouse:['roundhouse','kick'],sweep:['sweep'],slash:['slash','sword_slash'],sword_slash:['sword_slash','slash'],thrust:['thrust','sword_thrust'],sword_thrust:['sword_thrust','thrust'],guard:['guard','block'],block:['block','guard'],dodge:['dodge','evade'],parry:['parry'],hit_react:['hit_react','hit'],knockback:['knockback','fall'],fall:['fall','knockback'],get_up:['get_up','getup','stand_up'],dash:['dash','run'],teleport:['teleport','dash'],spin:['spin','turn'],slam:['slam','attack']};
  let action=null,matched=null;
  for(const candidate of (aliases[key]||[key])){
    const found=rig.vrmActions?.[candidate];
    if(found){action=found;matched=candidate;break;}
  }
  if(!action){
    if(rig.activeAction){rig.activeAction.fadeOut(.08);rig.activeAction=null;rig.activeActionName=null;}
    rig.vrmBones&&Object.values(rig.vrmBones).forEach(entry=>entry.node.quaternion.copy(entry.rest));
    return false;
  }
  if(rig.activeAction!==action){
    action.reset();action.enabled=true;action.setEffectiveWeight(1);action.fadeIn(.12).play();
    if(rig.activeAction)rig.activeAction.fadeOut(.12);
    rig.activeAction=action;rig.activeActionName=matched;rig.activeActionStart=t;
  }
  // setTime() makes frame sampling deterministic: the same frame index always yields the same pose.
  rig.mixer.setTime(Math.max(0,t-Number(rig.activeActionStart??shotStart)));
  return true;
}

function applyVrmPerformance(rig,actor,t,shot,voiceFrame,visemeEvent){
  if(!rig.vrm)return;
  const d={};const start=Number(shot.startSeconds||0),elapsed=Math.max(0,t-start);
  // Restore humanoid rest pose before deterministic animation clip sampling. The pose clip is the base; procedural curves are additive.
  for(const entry of Object.values(rig.vrmBones||{}))entry.node.quaternion.copy(entry.rest);
  const idle=Motion.idleMotion(t,rig.character.characterId.length);
  addPose(d,'spine',-idle.breath,0,idle.sway);
  addPose(d,'chest',-idle.breath*.45,0,idle.sway*.5);
  addPose(d,'head',idle.head,Math.sin(t*.43)*.018,Math.sin(t*.66)*.012);
  addPose(d,'neck',idle.head*.32,0,0);
  const action=String(actor.action||'idle').toLowerCase();
  const phase=Motion.phaseProgress(actor.actionPhases,t,start,start+Number(shot.durationSeconds||1));
  const gate=phase.phase==='anticipation'?.25*(1-phase.progress):phase.phase==='action'?Motion.smootherstep(phase.progress):phase.phase==='follow-through'?1+Math.sin(phase.progress*Math.PI)*.10:phase.phase==='settle'?1-.1*(1-Motion.smootherstep(phase.progress)):1;
  if(action==='walk'||action==='run'||action==='sprint'){
    const rate=action==='walk'?1.8:2.75, amp=(action==='walk'?.52:.82)*gate;
    const legCycle=(offset)=>((elapsed*rate+offset)%1+1)%1;
    const step=(u)=>{
      // 62% planted stance, 38% swing: feet stay on the ground through most of the stride.
      if(u<.62){const q=u/.62;return {thigh:lerp(-.18,.18,q),knee:.06+.10*Math.sin(Math.PI*q),ankle:lerp(.12,-.10,q),lift:0};}
      const q=(u-.62)/.38;return {thigh:lerp(.18,-.30,Motion.smootherstep(q)),knee:.12+.82*Math.sin(Math.PI*q),ankle:lerp(-.10,.25,Motion.smootherstep(q)),lift:Math.sin(Math.PI*q)};
    };
    const L=step(legCycle(0)),R=step(legCycle(.5));
    addPose(d,'leftUpperLeg',L.thigh*amp,0,0);addPose(d,'rightUpperLeg',R.thigh*amp,0,0);
    addPose(d,'leftLowerLeg',L.knee*amp,0,0);addPose(d,'rightLowerLeg',R.knee*amp,0,0);
    addPose(d,'leftFoot',L.ankle*amp,0,0);addPose(d,'rightFoot',R.ankle*amp,0,0);
    addPose(d,'leftUpperArm',-R.thigh*amp*.75,0,0);addPose(d,'rightUpperArm',-L.thigh*amp*.75,0,0);
    addPose(d,'leftLowerArm',Math.max(0,-R.thigh)*.25*amp,0,0);addPose(d,'rightLowerArm',Math.max(0,-L.thigh)*.25*amp,0,0);
    addPose(d,'hips',0,0,Math.sin(elapsed*rate*Math.PI*2)*.035*amp);
    addPose(d,'spine',action==='run'||action==='sprint'?.14*amp:.035*amp,0,0);
  }
  if(action==='turn'){
    const u=Motion.smootherstep(phase.progress),dir=/left|kiri/i.test(String(actor.blocking||''))?-1:1;
    addPose(d,'head',0,dir*.56*u,0);addPose(d,'neck',0,dir*.30*u,0);addPose(d,'chest',0,dir*.18*u,0);addPose(d,'hips',0,dir*.08*u,0);
  }
  if(action==='reach'||action==='point'||action==='wave'||action==='cast'||action==='spellcast'){
    const u=Motion.smootherstep(phase.progress),hand=String(actor.hand||'right').toLowerCase()==='left'?'left':'right';
    const amount=action==='reach'?1.38:action==='point'?.96:action==='wave'?1.22:1.30;
    addPose(d,`${hand}UpperArm`,-.10*u,0,-amount*u);addPose(d,`${hand}LowerArm`,-.24*u,0,-.38*u);
    if(action==='wave'){addPose(d,`${hand}LowerArm`,0,0,Math.sin(t*8.5)*.25*u);addPose(d,`${hand}UpperArm`,0,0,Math.sin(t*8.5+.8)*.08*u);}
    if(action==='cast'||action==='spellcast'){addPose(d,'leftUpperArm',-.15*u,0,1.12*u);addPose(d,'leftLowerArm',-.22*u,0,.34*u);addPose(d,'rightUpperArm',-.15*u,0,-1.12*u);addPose(d,'rightLowerArm',-.22*u,0,-.34*u);}
    addPose(d,'spine',-.06*u,0,0);
  }
  if(action==='jump'||action==='jump_attack'){
    const j=Math.sin(Motion.clamp(phase.progress)*Math.PI);
    addPose(d,'leftUpperLeg',-.40*j,0,0);addPose(d,'rightUpperLeg',-.35*j,0,0);addPose(d,'leftLowerLeg',.5*j,0,0);addPose(d,'rightLowerLeg',.5*j,0,0);
    addPose(d,'leftUpperArm',-.48*j,0,.35*j);addPose(d,'rightUpperArm',-.48*j,0,-.35*j);addPose(d,'spine',-.12*j,0,0);
  }
  if(['crouch','kneel','block','guard'].includes(action)){
    const u=Motion.smootherstep(phase.progress);addPose(d,'hips',.34*u,0,0);addPose(d,'leftUpperLeg',-.55*u,0,0);addPose(d,'rightUpperLeg',-.55*u,0,0);addPose(d,'leftLowerLeg',.85*u,0,0);addPose(d,'rightLowerLeg',.85*u,0,0);
    if(action==='block'||action==='guard'){addPose(d,'leftUpperArm',-.8*u,0,.56*u);addPose(d,'leftLowerArm',-.75*u,0,.25*u);addPose(d,'rightUpperArm',-.8*u,0,-.56*u);addPose(d,'rightLowerArm',-.75*u,0,-.25*u);}
  }
  const beat=combatBeatAt(actor,t,shot);
  if(beat){
    const move=combatPose(d,beat);
    if(['hit_react','knockback'].includes(move))addPose(d,'head',-.20*Motion.smootherstep(beat.progress),0,.12);
  }
  // AI-authored joint keyframes can supply per-joint radians; apply on top of the action library.
  const keys=sampleKeyframes(actor.jointKeyframes,t);
  if(keys){
    const map={headRotation:'head',neckRotation:'neck',spineRotation:'spine',chestRotation:'chest',hipsRotation:'hips',leftArmRotation:'leftUpperArm',rightArmRotation:'rightUpperArm',leftForearmRotation:'leftLowerArm',rightForearmRotation:'rightLowerArm',leftLegRotation:'leftUpperLeg',rightLegRotation:'rightUpperLeg',leftKneeRotation:'leftLowerLeg',rightKneeRotation:'rightLowerLeg'};
    for(const [key,bone] of Object.entries(map)){const v=keys[key];if(Array.isArray(v))addPose(d,bone,Number(v[0]||0),Number(v[1]||0),Number(v[2]||0));}
  }
  const clipName=beat?.move||action;
  const hasClip=selectVrmAction(rig,clipName,t,start);
  applyBoneDeltas(rig,d,hasClip);
  const rootKey=sampleKeyframes(actor.rootKeyframes,t);
  const travel=motionTravelAt(rig.character.characterId,t);
  if(rootKey?.position){const p=rootKey.position;rig.root.position.set(rig.homePosition.x+travel+Number(p[0]||0),Number(p[1]||0),rig.homePosition.z+Number(p[2]||0));}
  else rig.root.position.set(rig.homePosition.x+travel,0,rig.homePosition.z);
  if(rootKey?.rotation)rig.root.rotation.set(Number(rootKey.rotation[0]||0),Number(rootKey.rotation[1]||0),Number(rootKey.rotation[2]||0));
  // Small action displacement and recoil preserve the shot blocking while a VRMA clip supplies detailed joints.
  if(beat){
    const env=Motion.attackEnvelope(beat.progress||0);const move=combatAliases[String(beat.move||beat.action||'').toLowerCase()]||'';
    const dir=String(beat.direction||'forward').toLowerCase();const side=dir==='left'?-1:dir==='right'?1:0;
    if(['jab','cross','hook','uppercut','kick','roundhouse','slash','thrust','jump_attack'].includes(move)){
      rig.root.position.x+=side*.11*env.strike;
      rig.root.position.z-=.12*env.strike;
      if(move==='jump_attack')rig.root.position.y+=.36*Math.sin(Math.PI*(beat.progress||0));
    }
    if(['hit_react','knockback'].includes(move)){rig.root.position.x+=side*.24*env.strike;rig.root.position.z+=.20*env.strike;}
  }
  setVrmFace(rig,actor,t,voiceFrame,visemeEvent);
  rig.vrm.update?.(1/FPS);
}

function updateAvatar(rig, actor, t, shot, voiceFrame, visemeEvent){
  // Reset the procedural rig to a deterministic rest pose on every sampled frame.
  // This avoids accumulated rotations when Chromium renders frames out of order or resumes.
  rig.root.position.set(rig.homePosition.x,0,rig.homePosition.z);
  rig.root.rotation.set(0,rig.homeYaw||0,0);
  rig.pelvis.position.set(0,.92,0);rig.pelvis.rotation.set(0,0,0);
  rig.torso.rotation.set(0,0,0);rig.head.rotation.set(0,0,0);
  rig.shoulders.forEach(j=>{j.group.rotation.set(0,0,0);j.forearm.rotation.set(0,0,0);});
  rig.legs.forEach(j=>{j.hip.rotation.set(0,0,0);j.knee.rotation.set(0,0,0);});
  const action=String(actor.action||"idle").toLowerCase();
  const {phase,progress}=activePhase(actor,t,shot);
  const phaseGate=phase==="anticipation"?0.22*(1-smooth(progress)):
                  phase==="action"?smooth(progress):
                  phase==="follow-through"?1+0.10*Math.sin(progress*Math.PI):
                  phase==="settle"?1-0.10*(1-smooth(progress)):1;
  const start=Number(shot.startSeconds||0), elapsed=Math.max(0,t-start);
  const walking=action==="walk"||action==="run";
  const rate=action==="run"?10.5:5.8;
  const stride=Math.sin(elapsed*rate);
  const gait=walking?phaseGate:0;
  const speed=action==="run"?1.55:0.82;
  const movePhase=(actor.actionPhases||[]).find(p=>p.phase==="action");
  const moveStart=movePhase?Number(movePhase.start):start;
  const moveEnd=movePhase?Number(movePhase.end):start+Number(shot.durationSeconds||1);
  const moveProgress=clamp((t-moveStart)/Math.max(.01,moveEnd-moveStart));
  const travel=motionTravelAt(rig.character.characterId,t);
  rig.root.position.x=rig.homePosition.x+travel;
  rig.root.position.z=rig.homePosition.z;
  rig.pelvis.position.y=.92+(walking?Math.abs(stride)*.065:Math.sin(t*1.8)*.014);
  rig.pelvis.rotation.z=Math.sin(t*1.9)*.025+Number(actor.bodySway||0)*.05*Math.sin(t*2.4);
  rig.torso.rotation.z=Math.sin(t*2.1)*.022+(walking?stride*.045*gait:0);
  rig.torso.rotation.x=action==="run"?.13*gait:action==="reach"?-.04*phaseGate:0;
  rig.legs[0].hip.rotation.z=stride*.53*gait+(action==="jump"?Math.sin(elapsed*3)*.75:0);
  rig.legs[1].hip.rotation.z=-stride*.53*gait;
  rig.legs[0].knee.rotation.z=Math.max(0,stride)*.68*gait;
  rig.legs[1].knee.rotation.z=Math.max(0,-stride)*.68*gait;
  rig.shoulders[0].group.rotation.z=-stride*.38*gait;
  rig.shoulders[1].group.rotation.z=stride*.38*gait;
  rig.shoulders[0].forearm.rotation.z=Math.max(0,-stride)*.18*gait;
  rig.shoulders[1].forearm.rotation.z=Math.max(0,stride)*.18*gait;
  rig.shoulders[0].group.rotation.x=Math.sin(t*1.15)*.025;
  rig.shoulders[1].group.rotation.x=Math.sin(t*1.15+.5)*.025;
  if(action==="reach"){
    const lift=smooth(moveProgress);
    rig.shoulders[1].group.rotation.z=lerp(0,-1.72,lift);
    rig.shoulders[1].forearm.rotation.z=lerp(0,-.42,lift)+Math.sin(t*8)*.035*lift;
    rig.pelvis.rotation.z+=-.035*lift;
  }
  if(action==="wave"){
    const wave=smooth(moveProgress);
    rig.shoulders[1].group.rotation.z=lerp(0,-1.55,wave)+Math.sin(t*8.5)*.28*wave;
    rig.shoulders[1].forearm.rotation.z=-.48+Math.sin(t*8.5+1)*.32*wave;
  }
  if(action==="point"){
    const point=smooth(moveProgress);
    rig.shoulders[1].group.rotation.z=lerp(0,-1.12,point);
    rig.shoulders[1].forearm.rotation.z=lerp(0,-.12,point);
    rig.torso.rotation.x-=.045*point;
  }
  if(action==="cast"||action==="spellcast"){
    const cast=smooth(moveProgress);
    rig.shoulders[0].group.rotation.z=lerp(0,1.25,cast)+Math.sin(t*5)*.035;
    rig.shoulders[1].group.rotation.z=lerp(0,-1.25,cast)-Math.sin(t*5)*.035;
    rig.shoulders[0].forearm.rotation.z=lerp(0,.28,cast);
    rig.shoulders[1].forearm.rotation.z=lerp(0,-.28,cast);
    rig.aura.visible=true;
  }
  if(["attack","punch","jab","cross","hook","uppercut","kick","roundhouse","sweep","sword_slash","slash","thrust","block","guard","dodge","parry","hit_react","knockback","jump_attack","fall","get_up","dash","teleport","spin","slam"].includes(action)){
    const anticipation=t<moveStart+.22?1-smooth((t-moveStart)/.22):0;
    const strike=smooth((t-(moveStart+.22))/Math.max(.1,(moveEnd-moveStart)*.55));
    const recover=smooth((t-(moveStart+.22+(moveEnd-moveStart)*.55))/Math.max(.1,(moveEnd-moveStart)*.25));
    rig.shoulders[1].group.rotation.z=-.45*anticipation-1.1*strike*(1-recover);
    rig.shoulders[1].forearm.rotation.z=.55*anticipation-.35*strike*(1-recover);
    rig.torso.rotation.x=.12*strike*(1-recover);
    rig.root.position.z-=.2*strike*(1-recover);
    if(["hook","cross","uppercut","jab"].includes(action)){rig.torso.rotation.y=(action==="hook"?.48:action==="cross"?.34:0)*strike;rig.shoulders[1].group.rotation.x=action==="uppercut"?-.75*strike:0;}
    if(["kick","roundhouse","sweep","jump_attack"].includes(action)){rig.legs[1].hip.rotation.z=action==="sweep"?-.9*strike:-1.05*strike;rig.legs[1].knee.rotation.z=action==="sweep"?.8*strike:1.0*strike;rig.torso.rotation.x=-.18*strike;}
    if(["block","guard","parry"].includes(action)){rig.shoulders[0].group.rotation.z=1.05*strike;rig.shoulders[1].group.rotation.z=-1.05*strike;rig.shoulders[0].forearm.rotation.z=.45*strike;rig.shoulders[1].forearm.rotation.z=-.45*strike;}
    if(["dodge","hit_react","knockback"].includes(action)){rig.torso.rotation.z=.42*strike;rig.head.rotation.z=-.18*strike;rig.root.position.x+=.28*strike;}
  }
  if(action==="kneel"||action==="crouch"||action==="sit"){
    const lower=smooth(moveProgress);
    const amount=action==="sit"?.48:.30;
    rig.pelvis.position.y=lerp(.92,.92-amount,lower);
    rig.legs[0].hip.rotation.z=lerp(rig.legs[0].hip.rotation.z,-.55,lower);
    rig.legs[1].hip.rotation.z=lerp(rig.legs[1].hip.rotation.z,.55,lower);
    rig.legs[0].knee.rotation.z=lerp(rig.legs[0].knee.rotation.z,.9,lower);
    rig.legs[1].knee.rotation.z=lerp(rig.legs[1].knee.rotation.z,-.9,lower);
    if(action==="sit")rig.torso.rotation.x-=.10*lower;
  }
  if(action==="fly"||action==="levitate"){
    rig.root.position.y=.35+Math.sin(t*2.2)*.09;
    rig.legs[0].hip.rotation.z=.45+Math.sin(t*2)*.06;
    rig.legs[1].hip.rotation.z=-.35+Math.sin(t*2+.7)*.06;
    rig.shoulders[0].group.rotation.z=.18+Math.sin(t*2.3)*.07;
    rig.shoulders[1].group.rotation.z=-.18-Math.sin(t*2.3+.7)*.07;
  }
  if(action==="fall"){
    const fall=smooth(moveProgress);
    rig.torso.rotation.x=lerp(0,1.05,fall);
    rig.root.position.y=lerp(0,-.35,fall);
    rig.legs[0].hip.rotation.z=lerp(0,.7,fall);
    rig.legs[1].hip.rotation.z=lerp(0,-.55,fall);
  }
  if(action==="get_up"){
    const rise=smooth(moveProgress);
    rig.root.position.y=lerp(-.32,0,rise);
    rig.torso.rotation.x=lerp(.78,0,rise);
    rig.pelvis.position.y=lerp(.62,.92,rise);
    rig.legs[0].hip.rotation.z=lerp(.65,0,rise);rig.legs[1].hip.rotation.z=lerp(-.55,0,rise);
    rig.legs[0].knee.rotation.z=lerp(.9,0,rise);rig.legs[1].knee.rotation.z=lerp(.8,0,rise);
  }
  if(action==="dash"||action==="teleport"){
    const dash=smooth(moveProgress);
    rig.root.position.x+=Math.sin(dash*Math.PI)*.22;
    rig.root.position.z-=.75*dash;
    rig.torso.rotation.x=.24*dash;
    rig.shoulders[0].group.rotation.z=.55*dash;rig.shoulders[1].group.rotation.z=-.55*dash;
    rig.aura.visible=true;
  }
  if(action==="spin"){
    const spin=smooth(moveProgress);
    rig.root.rotation.y+=Math.PI*2*spin;
    rig.shoulders[0].group.rotation.z=.85*Math.sin(spin*Math.PI);
    rig.shoulders[1].group.rotation.z=-.85*Math.sin(spin*Math.PI);
  }
  if(action==="slam"){
    const slam=smooth(moveProgress);
    rig.torso.rotation.x=lerp(-.15,.85,slam);
    rig.shoulders[1].group.rotation.z=lerp(-.25,-1.35,slam);
    rig.root.position.y-=.08*Math.sin(Math.PI*slam);
  }
  if(action==="dance"){
    rig.pelvis.rotation.z+=Math.sin(t*5.8)*.12;
    rig.torso.rotation.z+=Math.sin(t*5.8+.7)*.16;
    rig.shoulders[0].group.rotation.z+=Math.sin(t*5.8+Math.PI)*.38;
    rig.shoulders[1].group.rotation.z+=Math.sin(t*5.8)*.38;
  }
  if(action==="turn"){
    const dir=/left|kiri/i.test(String(actor.blocking||""))?-1:1;
    const turn=smooth(moveProgress);
    rig.root.rotation.y=rig.homeYaw+dir*.72*turn;
    rig.torso.rotation.y=dir*.18*turn;
    rig.head.rotation.y=-dir*.26*(1-smooth(clamp(moveProgress*2.2)));
  } else {
    rig.root.rotation.y=rig.homeYaw+Math.sin(t*.38)*.012;
  }
  if(action==="jump") rig.root.position.y=Math.abs(Math.sin(elapsed*3))*0.55*phaseGate;
  else rig.root.position.y=0;
  const expression=expressionAt(actor,t);
  const gaze=String(actor.gaze||"").toLowerCase();
  const gazeYaw=(gaze.includes("left")||gaze.includes("kiri")?-.25:gaze.includes("right")||gaze.includes("kanan")?.25:0);
  rig.head.rotation.y+=gazeYaw;
  rig.head.rotation.x=gaze.includes("up")||gaze.includes("atas")?-.15:gaze.includes("down")||gaze.includes("menunduk")?.12:0;
  const idle=Motion.idleMotion(t,rig.character.characterId.length);
  rig.head.rotation.z=Math.sin(t*1.4)*.018+idle.head;
  rig.torso.rotation.x+=idle.breath;
  rig.pelvis.rotation.z+=idle.sway*.35;
  // Optional fine-grained AI-authored transform channels override procedural defaults.
  const rootKey=sampleKeyframes(actor.rootKeyframes,t);
  if(rootKey?.position){
    const p=rootKey.position;
    const currentY=rig.root.position.y;
    rig.root.position.set(rig.homePosition.x+travel+Number(p[0]||0),currentY+Number(p[1]||0),rig.homePosition.z+Number(p[2]||0));
  }
  if(rootKey?.rotation)rig.root.rotation.set(Number(rootKey.rotation[0]||0),Number(rootKey.rotation[1]||0),Number(rootKey.rotation[2]||0));
  const joints=sampleKeyframes(actor.jointKeyframes,t);
  if(joints){
    const setRot=(obj,value)=>{if(value&&obj)obj.rotation.set(Number(value[0]||0),Number(value[1]||0),Number(value[2]||0));};
    setRot(rig.head,joints.headRotation);setRot(rig.torso,joints.torsoRotation);setRot(rig.pelvis,joints.pelvisRotation);
    setRot(rig.shoulders[0].group,joints.leftArmRotation);setRot(rig.shoulders[1].group,joints.rightArmRotation);
    setRot(rig.legs[0].hip,joints.leftLegRotation);setRot(rig.legs[1].hip,joints.rightLegRotation);
  }
  // Per-beat fight choreography layers on top of the base action. It is evaluated from absolute time.
  const activeBeat=combatBeatAt(actor,t,shot);
  // Weapon arcs and impact flashes are driven by the authored beat timeline, not random per-frame events.
  const beatMove=activeBeat?(combatAliases[String(activeBeat.move||activeBeat.action||"").toLowerCase()]||String(activeBeat.move||"").toLowerCase()):"";
  const slashTrail=rig.shoulders[1]?.slashTrail;
  if(slashTrail){
    const isBladeMove=["slash","thrust"].includes(beatMove);
    slashTrail.visible=Boolean(isBladeMove&&activeBeat);
    if(activeBeat&&isBladeMove){const envFx=Motion.attackEnvelope(activeBeat.progress||0);slashTrail.rotation.z=-.9+Number(activeBeat.progress||0)*1.55;slashTrail.material.opacity=.78*envFx.strike;slashTrail.scale.setScalar(.55+envFx.strike*.72);}
    else slashTrail.material.opacity=0;
  }
  let impactAge=-1;
  if(activeBeat&&activeBeat.impactSeconds!==undefined)impactAge=t-Number(activeBeat.impactSeconds);
  const impactVisible=impactAge>=0&&impactAge<.20&&["jab","cross","hook","uppercut","kick","roundhouse","slash","thrust","jump_attack","slam"].includes(beatMove);
  rig.impactRing.visible=impactVisible;
  if(impactVisible){const q=clamp(impactAge/.20);rig.impactRing.scale.setScalar(.45+q*1.65);rig.impactMaterial.opacity=(1-q)*.8;}
  else rig.impactMaterial.opacity=0;
  if(activeBeat){
    const pose={};const move=combatPose(pose,activeBeat);const env=Motion.attackEnvelope(activeBeat.progress||0);
    const addRot=(obj,v)=>{if(obj&&v)obj.rotation.set(obj.rotation.x+v[0],obj.rotation.y+v[1],obj.rotation.z+v[2]);};
    const side=String(activeBeat.hand||'right').toLowerCase()==='left'?0:1;
    const other=side===0?1:0;
    addRot(rig.torso,pose.spine||[0,0,0]);addRot(rig.torso,pose.chest||[0,0,0]);addRot(rig.pelvis,pose.hips||[0,0,0]);
    addRot(rig.head,pose.head||[0,0,0]);
    addRot(rig.shoulders[0].group,pose.leftUpperArm||[0,0,0]);addRot(rig.shoulders[1].group,pose.rightUpperArm||[0,0,0]);
    addRot(rig.shoulders[0].forearm,pose.leftLowerArm||[0,0,0]);addRot(rig.shoulders[1].forearm,pose.rightLowerArm||[0,0,0]);
    addRot(rig.legs[0].hip,pose.leftUpperLeg||[0,0,0]);addRot(rig.legs[1].hip,pose.rightUpperLeg||[0,0,0]);
    addRot(rig.legs[0].knee,pose.leftLowerLeg||[0,0,0]);addRot(rig.legs[1].knee,pose.rightLowerLeg||[0,0,0]);
    const dir=String(activeBeat.direction||'forward').toLowerCase();const dirSign=dir==='left'?-1:dir==='right'?1:0;
    if(['jab','cross','hook','uppercut','kick','roundhouse','slash','thrust','jump_attack'].includes(move)){
      rig.root.position.x+=dirSign*.12*env.strike;
      rig.root.position.z-=Number(activeBeat.lunge||.20)*env.strike;
      if(move==='jump_attack')rig.root.position.y+=Number(activeBeat.jumpHeight||.45)*Math.sin(Math.PI*(activeBeat.progress||0));
      rig.root.rotation.y+=dirSign*.10*env.strike;
    }
    if(move==='dodge'){rig.root.position.x+=Number(activeBeat.dodgeDistance||.42)*(dirSign||1)*env.strike;}
    if(move==='hit_react'||move==='knockback'){rig.root.position.x+=Number(activeBeat.recoilDistance||.32)*(dirSign||-1)*env.strike;rig.root.position.z+=.18*env.strike;}
    // Tiny impact recoil on the receiving body; explicit defender beat still defines the primary reaction.
    if(activeBeat.impactSeconds!==undefined){const dt=t-Number(activeBeat.impactSeconds);if(dt>=0&&dt<.18){rig.torso.rotation.x-=Math.sin(Math.PI*dt/.18)*.06;}}
  }
  const activeSpeakers=Array.isArray(voiceFrame?.activeSpeakers)?voiceFrame.activeSpeakers:null;
  const fallbackSpeaker=project.audio?.voiceoverCharacterId||(project.characters?.length===1?rig.character.characterId:"");
  const speakerIsActive=PhonemeViseme.eventBelongsToCharacter(visemeEvent,rig.character.characterId,activeSpeakers,fallbackSpeaker,project.characters?.length||avatars.length);
  const viseme=visemeEvent?.viseme||voiceFrame?.viseme||"REST";
  const mouthOpen=speakerIsActive?Number(voiceFrame?.mouthOpen||0):0;
  const visemeOpenness={AA:1.0,EE:.34,EH:.52,OH:.82,OO:.48,MBP:.015,FV:.24,DENTAL:.25,REST:.015};
  const visemeShape={AA:1.30,EE:.66,EH:.90,OH:1.15,OO:.78,MBP:.58,FV:.76,DENTAL:.70,REST:1.0};
  const drivenOpen=visemeEvent?visemeOpenness[viseme]??.25:mouthOpen*.78;
  rig.mouth.scale.y=.08+drivenOpen*(.45+.55*mouthOpen);
  rig.jaw.position.y=-.14-drivenOpen*.028;
  rig.mouth.scale.x=visemeShape[viseme]??1;
  const exp=String(expression.expression||"").toLowerCase(),strength=Number(expression.intensity||.2);
  const smile=/smile|senyum|happy|bahagia|takjub|wonder/.test(exp);
  const angry=/angry|marah|determined|tegas/.test(exp);
  const worried=/worried|ragu|fear|cemas|curiga/.test(exp);
  rig.mouth.rotation.z=smile?0:worried?.05:0;
  rig.brows[0].rotation.z=(angry?.18:worried?-.12:0)*strength;
  rig.brows[1].rotation.z=(angry?-.18:worried?.12:0)*strength;
  const blinkPeriod=3.3+(rig.character.characterId.length%7)*.31;
  const blink=((t+rig.character.characterId.length*.13)%blinkPeriod);
  const blinkScale=blink<.10?Math.max(.06,blink/.10):blink<.18?Math.max(.06,1-(blink-.10)/.08):1;
  rig.eyes.forEach((e,i)=>{e.scale.y=.78*blinkScale;if(rig.eyePupils?.[i])rig.eyePupils[i].scale.y=blinkScale; if(rig.eyeHighlights?.[i])rig.eyeHighlights[i].visible=blinkScale>.3;});
  rig.hairLocks?.forEach((lock,i)=>{lock.rotation.z=Math.sin(t*3.2+i*.8)*.025+stride*.035*gait;lock.rotation.x=Math.sin(t*2.2+i*.55)*.018;});
  const motionLevel=Number(voiceFrame?.bodySway||.02)+Number(voiceFrame?.beatPulse||0)*.08;
  rig.tails.forEach((tail,i)=>{tail.rotation.z=Math.sin(t*5.5+i)*.06+stride*.08*gait;tail.rotation.x=Math.sin(t*3.1+i*.6)*.045;});
  rig.aura.visible=Number(voiceFrame?.particleEmission||0)>.25;
  rig.aura.material.opacity=.025+Number(voiceFrame?.particleEmission||0)*.05;
  if(rig.mixer&&!rig.vrm){
    const name=action==="run"?"run":action==="walk"?"walk":action;
    const clip=rig.model.animations?.find(c=>c.name.toLowerCase().includes(name));
    if(clip){
      let active=rig.actions[clip.name];
      if(!active){active=rig.mixer.clipAction(clip);rig.actions[clip.name]=active;}
      if(rig.activeAction!==active){active.reset().fadeIn(.2).play();if(rig.activeAction)rig.activeAction.fadeOut(.2);rig.activeAction=active;}
    }
    rig.mixer.setTime(t);
    rig.model.traverse(o=>{
      if(o.morphTargetDictionary&&o.morphTargetInfluences){
        const d=o.morphTargetDictionary,inf=o.morphTargetInfluences;
        for(const [key,val] of Object.entries(d)){
          const n=key.toLowerCase();
          if(n.includes("jawopen")||n.includes("mouthopen"))inf[val]=mouthOpen;
          else if(n.includes("blink"))inf[val]=1-blinkScale;
          else if(n.includes("smile"))inf[val]=smile?strength:0;
          else if(n.includes("viseme"))inf[val]=n.includes(viseme.toLowerCase())?mouthOpen:0;
        }
      }
    });
  }
  applyVrmPerformance(rig,actor,t,shot,voiceFrame,visemeEvent);
}
function getMotionFrame(frame){
  const arr=audioMotion.frames||[];
  return arr[clamp(frame,0,Math.max(0,arr.length-1))]||{};
}
function eventViseme(t,charId){
  const events=visemes.events||[];
  return events.find(e=>t>=Number(e.startSeconds)&&t<Number(e.endSeconds)&&(!e.characterId||e.characterId===charId))||null;
}
function updateFrame(frame){
  const t=frame/FPS;
  const active=activeSceneShot(t);
  const shot=active.shot||{},sceneDef=active.scene||{};
  const worldLabel=String(sceneDef.title||"")+" "+String(sceneDef.location||"")+" "+String(sceneDef.atmosphere||"");
  const activeWorld=worldType(worldLabel);
  Object.entries(environmentGroups).forEach(([type,group])=>{group.visible=type===activeWorld;});
  const fogColors={forest:"#172a40",city:"#111a32",fantasy:"#263e62",desert:"#9b744e",snow:"#b9d0e4",dojo:"#59483b",space:"#080c22",medieval:"#564c52",underwater:"#0d516a",volcano:"#382324",alien:"#2d244e"};
  if(scene){scene.fog.color.set(fogColors[activeWorld]||"#172a40");scene.background.set(fogColors[activeWorld]||"#172a40");}
  const cameraKeys=shot.camera?.keyframes||shot.cameraKeyframes||[];
  const c=cameraAt(cameraKeys,t,shot,sceneDef);
  camera.position.copy(vec(c.position,[3,2.3,9]));
  camera.lookAt(vec(c.target,[0,1,0]));
  camera.fov=Number(c.fov||38);camera.updateProjectionMatrix();
  camera.rotation.z+=Number(c.roll||0);
  const audioFrame=getMotionFrame(frame);
  let impactShake=0;
  for(const actor of (shot.actors||[]))for(const beat of (actor.combatBeats||[])){
    const start=Number(beat.startSeconds??beat.time??shot.startSeconds??0),dur=Number(beat.durationSeconds||.6);
    const impact=Number(beat.impactSeconds??(start+dur*.58));const dt=t-impact;
    if(dt>=0&&dt<.22)impactShake=Math.max(impactShake,Number(beat.cameraKick??.18)*Math.exp(-dt*18)*Math.sin(dt*92));
  }
  camera.rotation.z+=Math.sin(t*.8)*.0008+Number(audioFrame.cameraShake||0)*(Math.sin(t*31)*.5)+impactShake*.035;
  if(portal){
    portal.visible=t>=portalRevealAt;
    portal.rotation.y=Math.PI*.5+Math.sin(t*.35)*.06;
    portal.scale.setScalar(1+.025*Math.sin(t*2.1)+Number(getMotionFrame(frame).beatPulse||0)*.06);
    portalCore.material.opacity=.12+.12*(.5+.5*Math.sin(t*2.6));
    portalParticles.rotation.z=t*.12;
    if(dynamicLights[2]) dynamicLights[2].intensity=1.0+Number(getMotionFrame(frame).beatPulse||0)*.8;
  }
  const actors=shot.actors||[];
  avatars.forEach((rig,i)=>{
    const actor=actors.find(a=>a.characterId===rig.character.characterId)||{characterId:rig.character.characterId,action:"idle"};
    updateAvatar(rig,actor,t,shot,getMotionFrame(frame),eventViseme(t,rig.character.characterId));
  });
  renderer.render(scene,camera);
}

async function init(){
  [project,motionPlan,audioMotion,visemes]=await Promise.all(["project.json","motion_plan.json","audio_motion.json","visemes.json"].map(async name=>{
    try{return await (await fetch(`${DATA_PATH}/${name}`)).json();}catch{return {};}
  }));
  W=Number(project.production?.width||720);H=Number(project.production?.height||1280);
  FPS=Number(project.production?.fps||30);DURATION=Number(project.production?.targetDurationSeconds||45);
  renderer.setSize(W,H,false);canvas.width=W;canvas.height=H;
  seedRandom(String(project.projectId||project.title||"nexora"));
  buildWorld();
  const revealEvents=(motionPlan.scenes||[]).flatMap(sc=>(sc.shots||[]).flatMap(sh=>sh.vfxEvents||[]))
    .filter(e=>/portal|gerbang|cahaya/i.test(String(e.effect||""))).map(e=>Number(e.time||0));
  portalRevealAt=revealEvents.length?Math.min(...revealEvents):Infinity;
  avatars=(project.characters||[]).map((c,i)=>createAvatar(c,i));
  await loadCharacterModels();
  for(const rig of avatars)if(!window.runtimeInfo.characters.some(c=>c.characterId===rig.character.characterId))window.runtimeInfo.characters.push({characterId:rig.character.characterId,name:rig.character.name,type:"procedural-placeholder",boneCount:0,expressionCount:0});
  camera.aspect=W/H;camera.updateProjectionMatrix();
  updateFrame(0);
  window.renderFrame=(f)=>updateFrame(Number(f)||0);
  window.ready=true;
}
init().catch(err=>{console.error(err);window.err=err.message;});
