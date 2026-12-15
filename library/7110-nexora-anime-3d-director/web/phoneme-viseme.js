// NEXORA Phoneme-to-Viseme map for VRM 1.0 expressions and optional custom morphs.
export const PHONEME_TO_VISEME={
  AA:{aa:1},AH:{aa:.82},AE:{aa:.72,ih:.18},EH:{ee:.4,ih:.6},EE:{ee:1},IH:{ih:1},
  OH:{oh:1},AO:{oh:.7,aa:.3},OO:{ou:1},UW:{ou:1},UH:{ou:.55,aa:.15},
  MBP:{},FV:{ih:.15,ee:.12},DENTAL:{ih:.42},REST:{},SIL:{},
  A:{aa:1},B:{},C:{ih:.5},D:{aa:.78},E:{ee:1},F:{ou:.55},G:{ih:.1},H:{ee:.25},X:{}
};
export const VISEME_OPENNESS={AA:1,AH:.9,AE:.78,EH:.78,EE:.7,IH:.54,OH:.76,AO:.78,OO:.62,UW:.6,UH:.55,MBP:0,FV:.35,DENTAL:.4,REST:0,SIL:0,A:1,B:0,C:.6,D:.9,E:.7,F:.5,G:.45,H:.3,X:0};
export function vrmExpressionValues(label){return PHONEME_TO_VISEME[String(label||'REST').toUpperCase()]||{};}
export function applyViseme(manager,label,amplitude=1){
  if(!manager)return;
  const key=String(label||'REST').toUpperCase(),values=vrmExpressionValues(key),gain=Math.max(0,Math.min(1,Number(amplitude)));
  for(const name of ['aa','ih','ou','ee','oh'])manager.setValue(name,0);
  for(const [name,value] of Object.entries(values))manager.setValue(name,value*(.28+.72*gain));
  return {viseme:key,openness:(VISEME_OPENNESS[key]??0)*gain,active:Object.keys(values).length>0};
}

// Never broadcast an unmapped dialogue cue to every avatar.
export function eventBelongsToCharacter(event, characterId, activeSpeakers, fallbackSpeaker, characterCount=1){
  const explicit=event?.characterId;
  if(explicit) return explicit===characterId;
  if(Array.isArray(activeSpeakers)) return activeSpeakers.includes(characterId);
  if(fallbackSpeaker) return fallbackSpeaker===characterId;
  return Number(characterCount)===1;
}
