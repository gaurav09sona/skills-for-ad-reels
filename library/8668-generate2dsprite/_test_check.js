
const $=s=>document.querySelector(s),$$=s=>document.querySelectorAll(s);
const API=window.location.origin;
let D={anim:[],static:[]};
const esc=s=>{const d=document.createElement('div');d.textContent=s;return d.innerHTML};
const jsEsc=s=>s.replace(/\\/g,'\\\\').replace(/'/g,"\\'").replace(/"/g,'\\"');

const dl=(p,l)=>'<a class="img-dl" href="'+API+'/'+p+'" download title="下载">&#11015; 下载</a>';
const delBtn=(p)=>'<a class="img-del" href="javascript:void(0)" onclick="delFile(\''+jsEsc(p)+'\')" title="删除">删除</a>';

if(window.location.protocol==='file:'){
  document.body.innerHTML='<div style="display:flex;align-items:center;justify-content:center;height:100vh;text-align:center;padding:20px"><div><h1 style="font-size:1.8rem;margin-bottom:14px">游戏精灵工坊</h1><p style="color:#888;margin-bottom:20px">请运行 winrun.bat (Windows) 或 macrun.command (Mac) 启动服务</p></div></div>';
  throw new Error('file://');
}

async function delFile(relPath){
  if(!confirm('确定删除该文件？此操作不可撤销。'))return;
  try{const r=await fetch(API+'/api/delete-file',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({path:relPath})});const j=await r.json();if(j.error){alert(j.error);return}await reloadData()}catch(e){alert('删除失败: '+e.message)}
}

function openLightbox(src,label){
  const ov=$('#lbOverlay'),img=$('#lbImg'),lbl=$('#lbLabel');
  img.style.opacity='0';img.style.filter='';img.style.background='';img.style.mixBlendMode='';
  lbl.textContent=label||'';ov.classList.add('on');
  const fullSrc=API+'/'+src;img.dataset.origSrc=fullSrc;
  img.onload=()=>{img.style.opacity='1'};
  img.src=fullSrc;
  bgPreviewMode='none';
}
function closeLightbox(){$('#lbOverlay').classList.remove('on')}

let bgPreviewMode='none',bgSolidColor='#2ecc71';
function previewBgMode(mode){
  bgPreviewMode=mode;
  $$('.card img, .frame-cell img, .gif-cell img').forEach(img=>{
    if(mode==='alpha'){img.style.filter='grayscale(100%) invert(100%)';img.style.background='#000';img.style.mixBlendMode='normal'}
    else if(mode==='solid'){img.style.background=bgSolidColor;img.style.filter='';img.style.mixBlendMode='normal'}
    else{img.style.background='';img.style.filter='';img.style.mixBlendMode=''}
  });
}
function pickBgColor(){const inp=$('#bgColorInput');if(inp)inp.click()}
function onBgColorChange(v){bgSolidColor=v;$$('.bg-color-pick').forEach(p=>p.style.background=v);if(bgPreviewMode==='solid')previewBgMode('solid')}

function updateStats(){
  const a=D.anim.length,s=D.static.length;
  $('#aText').textContent=a+' 个动画资源';$('#xText').textContent=s+' 个静态资源';
  $('#aDot').className='dot '+(a>0?'on':'');$('#xDot').className='dot '+(s>0?'on':'');
  $('#sDot').className='dot on';$('#sText').textContent='服务运行中';
}

function renderCards(type){
  const g=$('#'+('anim'===type?'gAnim':'gStatic'));
  const q=$('#'+('anim'===type?'sAnim':'sStatic')).value.toLowerCase();
  let list=D[type]||[];
  if(q)list=list.filter(h=>h.name.toLowerCase().includes(q)||h.sourceFile.toLowerCase().includes(q));
  if(!list.length){g.innerHTML='<div class="empty"><div class="empty-icon">'+('anim'===type?'&#127916;':'&#128444;')+'</div><div class="empty-text">暂无'+('anim'===type?'动画':'静态')+'资源</div><div style="color:var(--txt3);font-size:.82rem;margin-top:6px">拖放或上传文件开始处理</div></div>';return}
  let html='';
  list.forEach(h=>{
    const dir=h.dir;
    html+='<div class="card"><div class="card-head"><div class="card-name">'+esc(h.name)+'<button class="card-copy" onclick="copyName(this,\''+esc(h.name)+'\')" title="复制名称"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button></div><div class="card-btns"><button class="cb-re" onclick="reprocess(\''+esc(dir)+'\')" title="重新处理">&#8635;</button><a class="cb-dl" href="'+API+'/download?dir='+encodeURIComponent(dir)+'" title="下载 ZIP">&#11015;</a><button class="br" onclick="startRen(\''+dir+'\',\''+esc(h.name)+'\')" title="重命名">&#9998;</button><button class="bd" onclick="startDel(\''+dir+'\',\''+esc(h.name)+'\')" title="删除">&#128465;</button></div></div><div class="card-tags"><span class="tag tag-type">'+('anim'===type?'动画':'静态')+'</span>';
    if(h.totalFrames)html+='<span class="tag tag-frames">'+h.totalFrames+' 帧</span>';
    if(h.grid)html+='<span class="tag tag-grid">'+h.grid+'</span>';
    if(h.gifFiles&&h.gifFiles.length)html+='<span class="tag tag-gif">'+h.gifFiles.length+' GIF</span>';
    html+='</div>';
    if(h.prompt)html+='<div class="card-prompt">'+esc(h.prompt)+'</div>';
    html+='<div class="img-row">';
    if(h.hasRaw)html+=imgCell(dir+'/raw.png','原图');
    if(h.hasClean)html+=imgCell(dir+'/clean.png','去背景');
    if(h.hasSheet)html+=imgCell(dir+'/sheet.png','精灵图');
    html+='</div>';
    if(h.hasGifs&&h.gifFiles&&h.gifFiles.length){
      html+='<div class="sec-title">GIF 动画</div><div class="gif-row">';
      h.gifFiles.forEach(g=>{html+='<div class="gif-cell"><img src="'+API+'/'+dir+'/gifs/'+g+'" loading="lazy" onclick="openLightbox(\''+dir+'/gifs/'+g+'\',\''+esc(g.replace('.gif',''))+'\')"><div class="gl">'+esc(g.replace('.gif',''))+'</div><a href="'+API+'/'+dir+'/gifs/'+g+'" download>下载</a>'+delBtn(dir+'/gifs/'+g)+'</div>'});
      html+='</div>';
    }
    if(h.hasStrips&&h.stripFiles&&h.stripFiles.length){
      const stripCN={down:'下方向',left:'左方向',right:'右方向',up:'上方向'};
      html+='<div class="sec-title">方向条</div><div class="img-row">';
      h.stripFiles.forEach(s=>{const sn=s.replace('-strip.png','');html+=imgCell(dir+'/strips/'+s,stripCN[sn]||sn)});
      html+='</div>';
    }
    if(h.hasFrames&&h.frameFiles&&h.frameFiles.length){
      const dirs=['down','left','right','up'],dirCN={down:'下',left:'左',right:'右',up:'上'};
      const isDirGroup=dirs.some(d=>h.frameFiles.some(f=>f.startsWith(d+'-')));
      if(isDirGroup){
        html+='<div class="sec-title">帧列表 ('+h.frameFiles.length+' 帧)</div>';
        dirs.forEach(d=>{const group=h.frameFiles.filter(f=>f.startsWith(d+'-'));if(!group.length)return;
          html+='<div class="sec-title" style="padding-left:12px;margin-top:8px;font-size:.78rem">'+dirCN[d]+' ('+group.length+' 帧)</div><div class="frames-grid">';
          group.forEach(f=>{html+='<div class="frame-cell"><img src="'+API+'/'+dir+'/frames/'+f+'" loading="lazy" onclick="openLightbox(\''+dir+'/frames/'+f+'\',\''+esc(f.replace('.png',''))+'\')"><div class="fl">'+esc(f.replace('.png',''))+'</div><a href="'+API+'/'+dir+'/frames/'+f+'" download>下载</a>'+delBtn(dir+'/frames/'+f)+'</div>'});
          html+='</div>'});
      }else{
        html+='<div class="sec-title">帧列表 ('+h.frameFiles.length+' 帧)</div><div class="frames-grid">';
        h.frameFiles.forEach(f=>{html+='<div class="frame-cell"><img src="'+API+'/'+dir+'/frames/'+f+'" loading="lazy" onclick="openLightbox(\''+dir+'/frames/'+f+'\',\''+esc(f.replace('.png',''))+'\')"><div class="fl">'+esc(f.replace('.png',''))+'</div><a href="'+API+'/'+dir+'/frames/'+f+'" download>下载</a>'+delBtn(dir+'/frames/'+f)+'</div>'});
        html+='</div>';
      }
      html+='<div class="sec-title">全帧动画 GIF</div><div class="gif-row"><div class="gif-cell"><img id="fullGif-'+esc(dir.replace(/[^a-zA-Z0-9]/g,'_'))+'" src="'+API+'/api/full-gif?dir='+encodeURIComponent(dir)+'&t='+h.mtime+'" loading="lazy" onclick="openLightbox(\'api/full-gif?dir='+encodeURIComponent(dir)+'\',\'全帧动画\')" onerror="this.parentElement.innerHTML=\'<div class=\\\'gl\\\'>生成中...</div>\'"><div class="gl">全帧 ('+h.frameFiles.length+' 帧)</div><a href="'+API+'/api/full-gif?dir='+encodeURIComponent(dir)+'" download>下载</a><a class="img-del" href="javascript:void(0)" onclick="this.closest(\'.gif-cell\').remove()" title="删除">删除</a></div></div>';
    }
    html+='<div class="card-top" onclick="window.scrollTo({top:0,behavior:\'smooth\'})" title="回到顶部"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M18 15l-6-6-6 6"/></svg></div></div>';
  });g.innerHTML=html;
}
function imgCell(p,label){return '<div class="img-cell"><img src="'+API+'/'+p+'" loading="lazy" onclick="openLightbox(\''+p+'\',\''+esc(label)+'\')"><div class="img-label">'+esc(label)+'</div>'+dl(p,label)+delBtn(p)+'</div>'}
function copyName(btn,name){navigator.clipboard.writeText(name).then(()=>{btn.classList.add('copied');setTimeout(()=>btn.classList.remove('copied'),1200)})}
async function reprocess(dir){
  if(!confirm('确定从原图重新处理？'))return;
  setLoading(true);
  const isAnim=dir.includes('output-1');
  const cs=isAnim?$('#cellSize').value:$('#cellSizeS').value;
  const bt=isAnim?$('#bgThreshold').value:$('#bgThresholdS').value;
  const bf=isAnim?$('#bgFeather').value:$('#bgFeatherS').value;
  const be=isAnim?$('#bgEdgeMode').value:$('#bgEdgeModeS').value;
  const bs=isAnim?$('#bgSpill').value:$('#bgSpillS').value;
  try{const r=await fetch(API+'/api/reprocess',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({dir:dir,cell_size:cs,bg_threshold:bt,bg_feather:bf,bg_edge_mode:be,bg_spill:bs})});
  const j=await r.json();if(j.error){alert(j.error)}else{await reloadData()}}catch(e){alert('重新处理失败: '+e.message)}finally{setLoading(false)}
}
function renderAll(){renderCards('anim');renderCards('static');updateStats();updateFileSelect();if(bgPreviewMode!=='none')setTimeout(()=>previewBgMode(bgPreviewMode),50)}

let _isUploading=false;
let _loadStart=0;
function setLoading(on){
  _isUploading=on;
  if(on){_loadStart=Date.now();$$('.card-head').forEach(h=>{h.classList.add('loading');h.style.setProperty('--load-pct','0%')})}
  else{$$('.card-head').forEach(h=>{h.classList.remove('loading');h.classList.add('loaded');setTimeout(()=>h.classList.remove('loaded'),800)})}
}
function tickLoading(pct){
  if(!_isUploading)return;
  const p=Math.min(pct,100);
  $$('.card-head.loading').forEach(h=>{h.style.setProperty('--load-pct',p+'%')});
}

function uploadWithProgress(fd,url){
  return new Promise((resolve,reject)=>{
    const xhr=new XMLHttpRequest();
    xhr.open('POST',url);
    xhr.upload.onprogress=e=>{if(e.lengthComputable)tickLoading(Math.round((e.loaded/e.total)*90))};
    xhr.onload=()=>{tickLoading(100);try{resolve(JSON.parse(xhr.responseText))}catch(er){reject(new Error('Invalid JSON'))}};
    xhr.onerror=()=>reject(new Error('Network error'));
    xhr.send(fd);
  });
}

async function upload(file,mode){
  const pgId=mode==='video'?'pgVideo':('anim'===mode?'pgAnim':'pgStatic');
  const pg=$('#'+pgId);pg.classList.add('on');const st=pg.querySelector('.prog-text');
  setLoading(true);
  const isStatic=mode==='static';
  const cs=$(isStatic?'#cellSizeS':'#cellSize').value;
  const bt=$(isStatic?'#bgThresholdS':'#bgThreshold').value;
  const bf=$(isStatic?'#bgFeatherS':'#bgFeather').value;
  const be=$(isStatic?'#bgEdgeModeS':'#bgEdgeMode').value;
  const bs=$(isStatic?'#bgSpillS':'#bgSpill').value;
  const fps=$(isStatic?'#vFpsS':'#vFps').value;
  const mf=$(isStatic?'#vMaxS':'#vMax').value;
  try{
    const fd=new FormData();
    fd.append('cell_size',cs);fd.append('bg_threshold',bt);fd.append('bg_feather',bf);
    fd.append('bg_edge_mode',be);fd.append('bg_spill',bs);
    if(mode==='video'){
      fd.append('file',file);fd.append('fps',fps);fd.append('max_frames',mf);
      st.textContent='正在抽帧去背景...';
      const j=await uploadWithProgress(fd,API+'/upload-video');
      if(j.error){alert('错误: '+j.error);setLoading(false);return}
    }else{
      fd.append('file',file);fd.append('mode',mode);st.textContent='正在处理...';
      const j=await uploadWithProgress(fd,API+'/upload');
      if(j.error){alert('错误: '+j.error);setLoading(false);return}
    }
    tickLoading(100);
    await reloadData();
  }catch(e){alert('上传失败: '+e.message)}finally{pg.classList.remove('on');setLoading(false)}
}
async function reloadData(){
  try{const r=await fetch(API+'/data.js?t='+Date.now());const t=await r.text();
  const m=t.match(/window\.heroesData\s*=\s*(\{[\s\S]*\});/);if(m){D=JSON.parse(m[1]);renderAll()}}catch(e){}
}

function updateFileSelect(){
  const all=[...D.anim,...D.static].filter(h=>h.hasRaw);
  const configs=[
    {wrapId:'geFileWrap',triggerId:'geFileTrigger',dataKey:'geFileVal'},
    {wrapId:'geFileSWrap',triggerId:'geFileSTrigger',dataKey:'geFileSVal'}
  ];
  configs.forEach(cfg=>{
    const wrap=$('#'+cfg.wrapId),dd=$('#'+cfg.wrapId.replace('Wrap','Dropdown')),trigger=$('#'+cfg.triggerId);
    if(!wrap||!dd)return;
    const curVal=wrap.dataset[cfg.dataKey]||'';
    dd.innerHTML='';
    if(!all.length){dd.innerHTML='<div class="ge-sel-empty">暂无已上传图片</div>';trigger.querySelector('.ge-sel-text').textContent='-- 先上传图片 --';wrap.dataset[cfg.dataKey]='';return}
    all.forEach(h=>{
      const val=h.dir+'/raw.png';
      const item=document.createElement('div');
      item.className='ge-sel-item'+(val===curVal?' selected':'');
      item.dataset.val=val;
      item.innerHTML='<span class="ge-sel-item-name" title="'+esc(h.name)+'">'+esc(h.name)+'</span>'
        +'<button class="cb-sm" title="复制名称" onclick="event.stopPropagation();copyText(\''+esc(h.name)+'\',this)"><svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button>'
        +'<button class="cb-sm" title="重命名" onclick="event.stopPropagation();startRen(\''+esc(h.dir)+'\',\''+esc(h.name)+'\')">&#9998;</button>'
        +'<button class="cb-sm cb-sm-del" title="删除" onclick="event.stopPropagation();startDel(\''+esc(h.dir)+'\',\''+esc(h.name)+'\')">&#128465;</button>';
      item.onclick=()=>selectFileItem(wrap,cfg.dataKey,val,h.name,dd);
      dd.appendChild(item);
    });
    if(curVal){
      const found=all.find(h=>h.dir+'/raw.png'===curVal);
      if(found)trigger.querySelector('.ge-sel-text').textContent=found.name;
      else{trigger.querySelector('.ge-sel-text').textContent='-- 先上传图片 --';wrap.dataset[cfg.dataKey]=''}
    }
  });
}
function selectFileItem(wrap,dataKey,val,name,dd){
  wrap.dataset[dataKey]=val;
  wrap.querySelector('.ge-sel-text').textContent=name;
  dd.querySelectorAll('.ge-sel-item').forEach(i=>{i.classList.toggle('selected',i.dataset.val===val)});
  wrap.classList.remove('open');
}
function toggleFilePicker(wrapId){
  const wrap=$('#'+wrapId);
  const wasOpen=wrap.classList.contains('open');
  $$('.ge-sel-wrap').forEach(w=>w.classList.remove('open'));
  if(!wasOpen)wrap.classList.add('open');
}
function copyText(text,btn){navigator.clipboard.writeText(text).then(()=>{btn.style.background='var(--ok)';btn.style.color='#fff';setTimeout(()=>{btn.style.background='';btn.style.color=''},1200)})}
document.addEventListener('click',e=>{if(!e.target.closest('.ge-sel-wrap'))$$('.ge-sel-wrap').forEach(w=>w.classList.remove('open'))});
function setupDrop(el){
  const m=el.dataset.m;
  el.addEventListener('click',()=>{if(m==='video')$('#videoInput').click();else{$('#fileInput').dataset.mode=m;$('#fileInput').click()}});
  el.addEventListener('dragover',e=>{e.preventDefault();el.classList.add('over')});
  el.addEventListener('dragleave',()=>el.classList.remove('over'));
  el.addEventListener('drop',e=>{e.preventDefault();el.classList.remove('over');if(e.dataTransfer.files.length)upload(e.dataTransfer.files[0],m)});
}
$('#fileInput').onchange=e=>{if(e.target.files.length)upload(e.target.files[0],e.target.dataset.mode);e.target.value=''};
$('#videoInput').onchange=e=>{if(e.target.files.length)upload(e.target.files[0],'video');e.target.value=''};
$$('.tab').forEach(b=>b.onclick=()=>{$$('.tab').forEach(t=>t.classList.remove('on'));$$('.panel').forEach(p=>p.classList.remove('on'));b.classList.add('on');$('#p-'+b.dataset.t).classList.add('on')});

let _searchTimer=null;
$('#sAnim').oninput=()=>{clearTimeout(_searchTimer);_searchTimer=setTimeout(()=>renderCards('anim'),300)};
$('#sStatic').oninput=()=>{clearTimeout(_searchTimer);_searchTimer=setTimeout(()=>renderCards('static'),300)};

async function applyGrid(mode){
  const isAnim=mode==='anim';
  const wrap=$('#'+(isAnim?'geFileWrap':'geFileSWrap'));
  const sel=wrap?(wrap.dataset.geFileVal||wrap.dataset.geFileSVal||''):'';
  const rows=parseInt($(isAnim?'#geRows':'#geRowsS').value)||4;
  const cols=parseInt($(isAnim?'#geCols':'#geColsS').value)||4;
  if(!sel){alert('请先选择图片');return}
  const srcPath=sel.replace(API+'/','').split('?')[0];
  setLoading(true);
  try{const r=await fetch(API+'/save-grid',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({source:srcPath,rows:rows,cols:cols,output_dir:srcPath.includes('output-1')?'output-1':'output-0'})});
  const j=await r.json();if(j.error){alert(j.error);setLoading(false);return}
  setTimeout(async()=>{await reloadData();setLoading(false)},2000);
  }catch(e){alert('错误: '+e.message);setLoading(false)}
}

let delDir=null;
function startDel(dir,name){delDir=dir;$('#delMsg').textContent='确定删除「'+name+'」？此操作不可撤销。';$('#delBg').classList.add('on')}
function closeDel(){$('#delBg').classList.remove('on');delDir=null}
$('#delOk').onclick=async()=>{if(!delDir)return;try{const r=await fetch(API+'/api/delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({path:delDir})});const j=await r.json();if(j.error){alert(j.error);return}await reloadData()}catch(e){alert('删除失败: '+e.message)}closeDel()};

let renDir=null;
function startRen(dir,name){renDir=dir;$('#renInput').value=name;$('#renBg').classList.add('on');setTimeout(()=>$('#renInput').focus(),100)}
function closeRen(){$('#renBg').classList.remove('on');renDir=null}
$('#renOk').onclick=async()=>{if(!renDir)return;const n=$('#renInput').value.trim();if(!n){alert('名称不能为空');return}try{const r=await fetch(API+'/api/rename',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({path:renDir,newName:n})});const j=await r.json();if(j.error){alert(j.error);return}await reloadData()}catch(e){alert('重命名失败: '+e.message)}closeRen()};
$('#renInput').onkeydown=e=>{if(e.key==='Enter')$('#renOk').click();if(e.key==='Escape')closeRen()};

function initChipSelectors(){
  $$('.pb-chips').forEach(group=>{
    const v=group.dataset.v;
    group.querySelectorAll('.pb-chip').forEach(ch=>{
      if(ch.dataset.val===v)ch.classList.add('on');
      ch.onclick=()=>{group.querySelectorAll('.pb-chip').forEach(c=>c.classList.remove('on'));ch.classList.add('on');group.dataset.v=ch.dataset.val;updateGridInfo();toggleRefUpload(group.id,group.dataset.v)};
    });
  });
  $$('.pb-stab').forEach(b=>{b.onclick=()=>{$$('.pb-stab').forEach(t=>t.classList.remove('on'));$$('.pb-subpanel').forEach(p=>p.classList.remove('on'));b.classList.add('on');$('#pt-'+b.dataset.pt).classList.add('on')}});
  updateGridInfo();
  setupRefUpload('as');setupRefUpload('sc');
}
function toggleRefUpload(groupId,value){
  if(groupId==='asRef')$('#asRefUpload').style.display=value==='yes'?'block':'none';
  else if(groupId==='scRef')$('#scRefUpload').style.display=value==='yes'?'block':'none';
}

function updateGridInfo(){
  const g=$('#asGrid').dataset.v;
  const info={'4x4':{r:4,c:4,dirs:4,frames:16,lbl:'行1下行2左行3右行4，每行中立→左前→中立→右前'},'6x6':{r:6,c:6,dirs:6,frames:36,lbl:'6行各6帧，支持六方向行走'},'8x8':{r:8,c:8,dirs:8,frames:64,lbl:'8行各8帧，支持八方向行走'},'2x2':{r:2,c:2,dirs:1,frames:4,lbl:'2行各2帧，单方向'},'1x4':{r:1,c:4,dirs:1,frames:4,lbl:'单行4帧横向序列'}};
  const i=info[g]||info['4x4'];
  $('#asLayout').textContent=i.lbl;
  $('#asFrameCount').textContent=i.frames+'帧等大等比例';
}

const typeEN={player:'hero character',npc:'NPC',creature:'creature/monster',animal:'animal',robot:'robot/mech',role:'RPG character',spell:'spell effect'};
const typeCN={player:'玩家',npc:'NPC',creature:'生物',animal:'动物',robot:'机械',role:'角色',spell:'法术'};
const viewEN={topdown:'top-down view',side:'side-scrolling view',quarter:'3/4 isometric view'};
const viewCN={topdown:'俯视',side:'侧视',quarter:'3/4'};
const actionEN={idle:'idle',walk:'walking',run:'running',sprint:'sprinting',attack:'attack',slash:'slash',single_slash:'single slash',back_slash:'back slash',half_slash:'half slash',cast:'casting',shoot:'shooting',push:'push',jump:'jumping',sit:'sitting',climb:'climbing',hurt:'hurt',death:'death',expression:'expression',water:'watering',combat_idle:'combat idle',rotate:'rotate',bounce:'bounce',dodge:'dodge',dash:'dash',float:'float',land:'land',takeoff:'takeoff',roll:'roll',parry:'parry',combo:'combo'};
const actionCN={idle:'待机',walk:'行走',run:'奔跑',sprint:'狂跑',attack:'攻击',slash:'斜杀',single_slash:'单手斩击',back_slash:'单手背斩',half_slash:'单手半斩',cast:'施法',shoot:'射击',push:'推力',jump:'跳跃',sit:'坐下',climb:'攀登',hurt:'受伤',death:'死亡',expression:'表情动作',water:'浇水',combat_idle:'战斗怠速',rotate:'旋转',bounce:'弹跳',dodge:'闪躲',dash:'冲刺',float:'漂浮',land:'落地',takeoff:'起飞',roll:'翻滚',parry:'格挡',combo:'连击'};
const styleEN={pixel:'pixel art',hd:'high definition',retro:'retro style',mechanical:'mechanical style',cyber:'cyberpunk style',handpaint:'hand-painted style',flat:'flat style'};
const styleCN={pixel:'像素',hd:'高清',retro:'复古',mechanical:'机械',cyber:'赛博',handpaint:'手绘',flat:'扁平'};
const scTypeEN={props:'props',weapon:'weapon',equip:'equipment',item:'item',icon:'icon',deco:'decoration',particle:'particle',light:'light effect'};
const scTypeCN={props:'道具',weapon:'武器',equip:'装备',item:'物品',icon:'图标',deco:'装饰',particle:'粒子',light:'光线'};
const scStyleEN={pixel:'pixel art',hd:'high definition',proj:'project style',retro:'retro style',mechanical:'mechanical style',cyber:'cyberpunk style'};
const scStyleCN={pixel:'像素',hd:'高清',proj:'项目风格',retro:'复古',mechanical:'机械',cyber:'赛博'};

const actionBioEN={
idle:'Relaxed weight distribution, natural standing pose, slight breathing motion in chest, arms hanging loose',
walk:'Alternating diagonal limb movement, planted feet, forward momentum, arms swinging symmetrically, torso upright with gentle rotation',
run:'Dynamic stride with wide leg extension, both feet off ground at mid-phase, arms pumping vigorously, torso leaning forward, shifted center of gravity',
sprint:'Maximum forward lean, explosive leg push-off, rapid arm swing, high knee lift, momentum conservation, kinetic energy peak',
attack:'Wind-up anticipation phase, forward kinetic step, torso rotation with momentum, striking arc execution, follow-through recovery stance',
slash:'Shifting weight forward, sweeping arc slash with arm extension, torso rotation, follow-through momentum, wide stride with planted feet',
single_slash:'Single arm forward extension, decisive downward slash trajectory, shifted center of gravity, impact reaction stance',
back_slash:'Backward torso twist, reverse arm swing arc, momentum reversal, recoil effect stance, weight shifting to rear leg',
half_slash:'Partial arc execution, controlled arm extension, moderate torso rotation, anticipation-to-action transition frame',
cast:'Raised arms with extended fingers, torso upright with slight arch, energy gathering pose, weight on back foot, anticipation motion',
shoot:'Forward aim with extended arms, stable planted feet, focused stance, weight distribution balanced, recoil-ready posture',
push:'Both arms extended forward, forward lean with planted feet, kinetic energy transfer, impact reaction pose, core muscles tensed',
jump:'Crouching preparation phase, explosive upward push-off, mid-air jump pose with tucked or extended legs, airborne trajectory',
sit:'Lowered center of gravity, weight on seat, relaxed limbs, natural seated posture, torso slightly reclined',
climb:'Alternating arm reach overhead, gripping hands, bent knees with foot placement, weight bearing on limbs, spine flexing',
hurt:'Impact reaction force, backward recoil, off-balance stance, staggering pose, kinetic energy dissipation through body',
death:'Loss of balance, ragdoll trajectory, backward energy collapse, knees buckling, torso crashing down, sliding to rest',
expression:'Facial muscle tension, upper body gesture, arm movement for emphasis, weight shift, emotional body language',
water:'Forward reach with arm extension, bending at waist, pouring motion, weight on front foot, controlled movement arc',
combat_idle:'Wide battle stance, knees bent, guard position with raised arms, lowered center of mass, weight ready to shift',
rotate:'Torso rotation around central axis, momentum conservation, fluid circular motion, balanced pivot stance',
bounce:'Elastic compression at ground contact, explosive upward spring, airborne apex, gravity descent, coiled spring posture',
dodge:'Lateral weight shift, quick evasive lean, off-balance recovery, dodge roll trajectory, rapid direction change',
dash:'Full forward lean, explosive leg push-off, maximum velocity pose, momentum-driven movement, arms streamlined',
float:'Suspended weightless pose, gentle arm and leg drift, minimal gravity effect, fluid body curves, hovering stance',
land:'Impact absorption, bent knees for shock, grounded stance, weight settling downward, recovery from airborne state',
takeoff:'Upward explosive force, toe push-off, arms reaching upward, body extending fully, anti-gravity launch pose',
roll:'Forward tumbling trajectory, tucked body posture, sequential ground contact, rotational momentum, fluid rolling arc',
parry:'Defensive arm deflection, braced stance with wide base, impact absorption, weight shifted to rear leg, counter-ready',
combo:'Rapid sequential strikes, alternating arm attacks, dynamic weight shifts between strikes, chained momentum transfer, fluid transition between poses'
};
const actionBioCN={
idle:'自然站立姿态，体重自然分布，胸部轻微呼吸起伏，双臂自然下垂',
walk:'对角肢体交替运动，双脚稳扎地面，向前动量，双臂对称摆动，躯干直立伴随轻微旋转',
run:'动态大步幅腿部伸展，中途双脚离地，双臂剧烈摆动，躯干前倾，重心转移',
sprint:'最大前倾角度，爆发式蹬地，快速摆臂，高抬膝，动量守恒，动能峰值',
attack:'预备蓄力姿态，向前动态步伐，躯干旋转带动力量，打击弧线，贯穿收招姿态',
slash:'重心前移，手臂伸展进行弧线斩击，躯干旋转，贯穿动量，宽步幅稳扎',
single_slash:'单臂前伸，果断向下斩击轨迹，重心转移，受力反应姿态',
back_slash:'躯干后旋，反向手臂摆动弧线，动量反转，反弹姿态，重心移至后腿',
half_slash:'半弧执行，受控手臂伸展，适度躯干旋转，预备到爆发的过渡帧',
cast:'双臂高举手指伸展，躯干直立微弓，蓄力姿态，重心在后脚，预备动作',
shoot:'双臂前伸瞄准，稳定站姿，专注姿态，体重均衡分布，后坐力就绪',
push:'双臂同时前伸，前倾扎稳，动能传递，受力反应姿态，核心肌群紧绷',
jump:'蹲伏准备阶段，爆发向上推力，滞空跳跃姿态，空中轨迹',
sit:'降低重心，体重在臀部，肢体放松，自然坐姿，躯干微后仰',
climb:'交替手臂上伸抓握，弯膝踩踏，肢体承重，脊柱收缩与伸展',
hurt:'受力冲击反应，向后反弹，失衡姿态，摇晃姿态，动能通过身体分散',
death:'失去平衡，布娃娃轨迹，向后能量坍塌，膝盖弯曲，躯干倒地',
expression:'面部肌肉张力，上身手势，手臂强调动作，重心转移，情绪肢体语言',
water:'手臂前伸，弯腰姿态，倾倒动作，重心在前脚，受控运动弧线',
combat_idle:'宽战斗站姿，膝盖弯曲，防御架势双臂抬起，降低重心，随时准备移动',
rotate:'躯干绕中心轴旋转，动量守恒，流畅圆周运动，平衡转体姿态',
bounce:'着地时弹性压缩，爆发向上弹起，空中最高点，重力下降，弹簧蓄势姿态',
dodge:'侧向重心转移，快速闪避倾斜，失衡恢复，闪避翻滚轨迹，快速变向',
dash:'全身前倾，爆发蹬地，最大速度姿态，动量驱动运动，双臂流线型',
float:'悬浮失重姿态，手臂腿部轻柔漂浮，最小重力效果，流畅身体曲线，悬停姿态',
land:'冲击吸收，弯膝缓冲，着地姿态，体重下沉，从空中恢复',
takeoff:'向上爆发力，脚尖蹬地，双臂上伸，全身伸展，反重力弹射姿态',
roll:'向前翻滚轨迹，蜷缩身体姿态，顺序地面接触，旋转动量，流畅翻滚弧线',
parry:'防御性手臂偏转，宽基底扎稳站姿，冲击吸收，重心移至后腿，反击就绪',
combo:'快速连续打击，交替手臂攻击，打击间动态重心转移，链式动量传递，姿态间流畅过渡'
};

const typeBodyEN={
player:'hero character with detailed human anatomy, articulated joints, muscular definition',
npc:'game NPC character with humanoid proportions, joint articulation, clear silhouette',
creature:'fantasy creature with anatomical structure, muscle groups, dynamic posture',
animal:'quadruped animal with natural anatomy, flexible spine, joint articulation, claw/paw detail',
robot:'mechanical robot with joint servos, armored plates, hydraulic limbs, rigid articulation',
role:'RPG character with class-specific outfit, weapon-ready pose, fantasy anatomy',
spell:'magical spell effect with energy particles, glowing trails, ethereal form, light emission'
};
const typeBodyCN={
player:'玩家角色，详细人体解剖结构，关节灵活，肌肉线条分明',
npc:'游戏NPC角色，人形比例，关节灵活，轮廓清晰',
creature:'奇幻生物，解剖结构分明，肌肉群组，动态姿态',
animal:'四足动物，自然解剖结构，灵活脊柱，关节灵活，爪/蹄细节',
robot:'机械机器人，关节伺服，装甲板，液压肢体，刚性关节',
role:'RPG角色，职业特色装备，武器就绪姿态，奇幻解剖',
spell:'魔法法术效果，能量粒子，发光轨迹，空灵形态，光线发射'
};

const gridDirInfo={'4x4':{rows:['第1行：向下行走4帧（中立→左脚前→中立→右脚前）','第2行：向左行走4帧','第3行：向右行走4帧','第4行：向上行走4帧'],dirs:4,framesPerDir:4,totalFrames:16},'6x6':{rows:['第1行：向下行走6帧','第2行：左下行走6帧','第3行：向左行走6帧','第4行：左上行走6帧','第5行：向右行走6帧','第6行：右上行走6帧'],dirs:6,framesPerDir:6,totalFrames:36},'8x8':{rows:['第1行：向下行走8帧','第2行：左下行走8帧','第3行：向左行走8帧','第4行：左上行走8帧','第5行：向右行走8帧','第6行：右上行走8帧','第7行：向上行走8帧','第8行：右下行走8帧'],dirs:8,framesPerDir:8,totalFrames:64},'2x2':{rows:['第1行：2帧','第2行：2帧'],dirs:1,framesPerDir:2,totalFrames:4},'1x4':{rows:['单行：4帧横向序列'],dirs:1,framesPerDir:4,totalFrames:4}};

function genAnimSprPrompt(){
  const type=$('#asType').dataset.v,action=$('#asAction').dataset.v,view=$('#asView').dataset.v;
  const grid=$('#asGrid').dataset.v,style=$('#asStyle').dataset.v,desc=$('#asDesc').value||'角色';
  const typeE=typeEN[type]||'character',typeC=typeCN[type]||'角色';
  const actE=actionEN[action]||'walking',actC=actionCN[action]||'行走';
  const viewE=viewEN[view]||'top-down view',viewC=viewCN[view]||'俯视';
  const styleE=styleEN[style]||'pixel art',styleC=styleCN[style]||'像素';
  const gi=gridDirInfo[grid]||gridDirInfo['4x4'];
  const bioE=actionBioEN[action]||actionBioEN.walk;
  const bioC=actionBioCN[action]||actionBioCN.walk;
  const bodyE=typeBodyEN[type]||typeBodyEN.player;
  const bodyC=typeBodyCN[type]||typeBodyCN.player;
  const viewFmtEN={topdown:'top-down orthographic view',side:'side-profile view',quarter:'3/4 isometric view'}[view]||'top-down view';
  const viewFmtCN={topdown:'正俯视视角',side:'侧视视角',quarter:'四分之三视角'}[view]||'俯视视角';

  const en='A '+grid+' '+styleE+' '+viewFmtEN+' '+actE+' sprite sheet, background solid magenta #FF00FF.\n'+
    typeE+' '+desc+', '+bodyE+', '+styleE+'.\n'+
    'Dynamics & Kinetics: '+bioE+'.\n'+
    gi.rows.join('\n')+'\n'+
    'All frames centered in cells, consistent proportions across frames, no grid lines, no cell borders, no overlap outside boundaries.\n'+
    'Motion arc clarity, keyframe animation sequence, fluid transition between frames.\n'+
    'No shadows, no text, no UI. '+gi.totalFrames+' frames, equal size and proportion.';
  const cn='一张'+grid+' '+styleC+viewFmtCN+actC+'精灵图，背景纯色品红#FF00FF。\n'+
    typeC+desc+'，'+bodyC+'，'+styleC+'。\n'+
    '运动工程学：'+bioC+'。\n'+
    gi.rows.join('\n')+'\n'+
    '所有帧角色在单元格内居中，各帧比例一致，不要画网格线，不要格子边框，不超出边框。\n'+
    '运动弧线清晰，关键帧动画序列，帧间流畅过渡。\n'+
    '无阴影、无文字、无UI。'+gi.totalFrames+'帧等大等比例。';
  return {en:en,cn:cn};
}

function genStructuredPrompt(){
  const isAnim=$('#asGrid').closest('.pb-subpanel').classList.contains('on');
  let result;
  if(isAnim){result=genAnimSprPrompt()}
  else{
    const type=$('#scType').dataset.v,grid=$('#scGrid').dataset.v,style=$('#scStyle').dataset.v,desc=$('#scDesc').value||'图标';
    const te=scTypeEN[type]||'props',tc=scTypeCN[type]||'道具';
    const se=scStyleEN[style]||'pixel art',sc=scStyleCN[style]||'像素';
    const nums=grid.split('x');const total=parseInt(nums[0])*parseInt(nums[1]);
    result={
      en:'A '+grid+' '+se+' '+te+' icon collection, background solid magenta #FF00FF.\n'+
        desc+'.\n'+
        'All icons centered in cells, no grid lines, no cell borders, must not exceed cell boundaries.\n'+
        'No shadows, no text, no UI.\n'+
        total+' '+te+' icons, equal size and proportion.',
      cn:'一张'+grid+' '+sc+tc+'图标合集，背景纯色品红#FF00FF。\n'+
        desc+'。\n'+
        '所有图标在格子内居中，不要画网格线，不要格子边框，不能超出格子边界。\n'+
        '无阴影、无文字、无UI。\n'+
        total+'个'+tc+'图标等大等比例。'
    };
  }
  structEn=result.en;structCN=result.cn;
  $('#pbEn').textContent=result.en;$('#pbCn').textContent=result.cn;
  $('#pbResultWrap').classList.add('on');
  ['pbEn','pbCn'].forEach(id=>{const pre=$('#'+id);const ta=$('#'+id+'Edit');const btn=$('#'+id+'Confirm');pre.classList.remove('editing');ta.classList.remove('editing');btn.classList.remove('on');ta.value=''});
}
let structEn='',structCN='';
function copyStructEn(){if(!structEn)return;navigator.clipboard.writeText(structEn).then(()=>{$$('.pb-copy')[0].textContent='已复制!';setTimeout(()=>{$$('.pb-copy')[0].textContent='复制英文版'},1500)})}
function copyStructCN(){if(!structCN)return;navigator.clipboard.writeText(structCN).then(()=>{$$('.pb-copy')[1].textContent='已复制!';setTimeout(()=>{$$('.pb-copy')[1].textContent='复制中文版'},1500)})}

function copyPromptText(lang){const t=lang==='en'?$('#pbEn').textContent:$('#pbCn').textContent;if(t)navigator.clipboard.writeText(t)}
function editPrompt(lang){const pre=lang==='en'?$('#pbEn'):$('#pbCn'),ta=lang==='en'?$('#pbEnEdit'):$('#pbCnEdit'),btn=lang==='en'?$('#pbEnConfirm'):$('#pbCnConfirm');ta.value=pre.textContent;pre.classList.add('editing');ta.classList.add('editing');btn.classList.add('on');ta.focus()}
function confirmEdit(lang){const pre=lang==='en'?$('#pbEn'):$('#pbCn'),ta=lang==='en'?$('#pbEnEdit'):$('#pbCnEdit'),btn=lang==='en'?$('#pbEnConfirm'):$('#pbCnConfirm');pre.textContent=ta.value;pre.classList.remove('editing');ta.classList.remove('editing');btn.classList.remove('on');if(lang==='en')structEn=ta.value;else structCN=ta.value}
function clearPrompt(lang){const pre=lang==='en'?$('#pbEn'):$('#pbCn'),ta=lang==='en'?$('#pbEnEdit'):$('#pbCnEdit'),btn=lang==='en'?$('#pbEnConfirm'):$('#pbCnConfirm');pre.textContent='';pre.classList.remove('editing');ta.value='';ta.classList.remove('editing');btn.classList.remove('on');if(lang==='en')structEn='';else structCN=''}

let refImages={as:null,sc:null};
function clearRefImg(prefix){refImages[prefix]=null;$('#'+prefix+'RefPreview').style.display='none';$('#'+prefix+'RefDrop').style.display='flex'}
function setupRefUpload(prefix){
  const drop=$('#'+prefix+'RefDrop'),file=$('#'+prefix+'RefFile'),preview=$('#'+prefix+'RefPreview'),img=$('#'+prefix+'RefImg');
  drop.onclick=()=>file.click();
  drop.addEventListener('dragover',e=>{e.preventDefault();drop.style.borderColor='var(--acc)'});
  drop.addEventListener('dragleave',()=>{drop.style.borderColor=''});
  drop.addEventListener('drop',e=>{e.preventDefault();drop.style.borderColor='';if(e.dataTransfer.files.length)handleRefFile(e.dataTransfer.files[0],prefix,img,preview,drop)});
  file.onchange=e=>{if(e.target.files.length)handleRefFile(e.target.files[0],prefix,img,preview,drop);e.target.value=''};
}
function handleRefFile(file,prefix,imgEl,previewEl,dropEl){
  if(!file.type.startsWith('image/'))return;
  const reader=new FileReader();
  reader.onload=e=>{imgEl.src=e.target.result;refImages[prefix]=e.target.result;previewEl.style.display='inline-block';dropEl.style.display='none'};
  reader.readAsDataURL(file);
}

function loadData(){try{if(window.heroesData)D=window.heroesData}catch(e){}renderAll()}
setupDrop($('#dAnim'));setupDrop($('#dStatic'));setupDrop($('#dVideo'));
loadData();initChipSelectors();
setInterval(async()=>{try{const r=await fetch(API+'/data.js?t='+Date.now());const t=await r.text();const m=t.match(/window\.heroesData\s*=\s*(\{[\s\S]*\});/);if(m){const nd=JSON.parse(m[1]);if(JSON.stringify(nd)!==JSON.stringify(D)){D=nd;renderAll()}}}catch(e){}},5000);
