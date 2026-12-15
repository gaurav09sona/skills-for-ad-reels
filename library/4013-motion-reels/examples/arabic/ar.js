// Arabic sample: rtl() first; text boxes keep left + width, text aligns to the right edge.
boot(()=>{
  rtl(); handle('@yourstudio');
  const W=$('world');
  W.insertAdjacentHTML('beforeend',`
    <div id="h1" class="abs serif" style="left:90px;top:380px;width:900px;font-size:96px"></div>
    <div id="h2" class="abs sans" style="left:90px;top:700px;width:900px;font-size:50px"></div>`);
  hl('h1','غرفة صغيرة، *بتخطيط جديد.*',cue('غرفة'));
  hl('h2','ثلاث خامات تصنع الفرق.',cue('ثلاث'));
  // swatches right to left: first named = rightmost
  swatch({name:'خشب البلوط', color:'#B08A62', x:720, y:820, size:270, a:cue('خشب')});
  swatch({name:'الكتان', color:'#E3DACB', x:405, y:820, size:270, a:cue('الكتان')});
  swatch({name:'الترافرتين', color:'#D6C6AE', x:90, y:820, size:270, a:cue('الترافرتين')});
});
