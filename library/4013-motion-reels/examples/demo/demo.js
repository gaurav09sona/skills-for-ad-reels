// Demo block: three shots stacked down the world (1080 x 1920 each); the camera slides down between them.
// Timeline from beats.txt (python ../../engine/beats.py beats.txt words.json). Placeholder photos from make_placeholders.py.
boot(()=>{
  const W=$('world'); const S2=1920, S3=3840;
  handle('@yourstudio');

  // shot 1: headline, then the plan draws on as it is named (walls first: the reference, then what sits in them)
  W.insertAdjacentHTML('beforeend',`
    <div id="h1" class="abs serif" style="left:90px;top:360px;width:900px;font-size:104px"></div>
    <div id="h1b" class="abs sans" style="left:92px;top:620px;width:900px;font-size:48px"></div>
    <svg id="plan" class="abs" style="left:90px;top:730px" width="900" height="495" viewBox="0 0 800 440">
      <g id="walls"><rect x="20" y="20" width="760" height="400" fill="none" stroke="var(--ink)" stroke-width="14"/></g>
      <g id="win"><line x1="300" y1="20" x2="520" y2="20" stroke="var(--paper)" stroke-width="16"/>
        <line x1="300" y1="13" x2="520" y2="13" stroke="var(--accent)" stroke-width="3"/><line x1="300" y1="27" x2="520" y2="27" stroke="var(--accent)" stroke-width="3"/></g>
      <g id="door"><line x1="640" y1="420" x2="740" y2="420" stroke="var(--paper)" stroke-width="16"/>
        <line x1="640" y1="420" x2="640" y2="320" stroke="var(--ink)" stroke-width="4"/>
        <path d="M 640 320 A 100 100 0 0 1 740 420" fill="none" stroke="var(--ink)" stroke-width="2" stroke-dasharray="8 6"/></g>
    </svg>`);
  hl('h1','A small room, *re-planned.*',cue('A small'));
  hl('h1b','First, the plan.',cue('First'));
  at('#walls',cue('Walls'),null,'draw',0.9);
  at('#win',cue('window'),null,'draw',0.7);
  at('#door',cue('door'),null,'draw',0.8);

  // shot 2: before / after wipe
  W.insertAdjacentHTML('beforeend',`<div id="h2" class="abs serif" style="left:90px;top:${S2+360}px;width:900px;font-size:96px"></div>`);
  hl('h2','Before. And *after.*',cue('Before'));
  beforeAfter({before:rel('photos/before.jpg'), after:rel('photos/after.jpg'), x:90, y:S2+520, w:900, h:900,
               a:cue('Before'), t:cue('after'), push:[1,1.04]});

  // shot 3: materials
  W.insertAdjacentHTML('beforeend',`<div id="h3" class="abs serif" style="left:90px;top:${S3+360}px;width:900px;font-size:96px"></div>`);
  hl('h3','Three materials do the *work.*',cue('Three'));
  swatch({name:'Oak', note:'floor', color:'#B08A62', x:90, y:S3+640, size:270, a:cue('Oak')});
  swatch({name:'Linen', note:'sofa', color:'#E3DACB', x:405, y:S3+640, size:270, a:cue('Linen')});
  swatch({name:'Travertine', note:'side table', color:'#D6C6AE', x:720, y:S3+640, size:270, a:cue('Travertine')});

  SHOTS=[[0,540,960,1],[cue('Before'),540,S2+960,1],[cue('Three'),540,S3+960,1]];
});
