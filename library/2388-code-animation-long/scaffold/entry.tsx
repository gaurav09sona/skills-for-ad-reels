import React from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadTamil} from '@remotion/google-fonts/NotoSansTamil';
import {Card, Locale, Localized, scenes} from './scenes';

const inter = loadInter('normal', {weights: ['700'], subsets: ['latin']});
const tamil = loadTamil('normal', {weights: ['700'], subsets: ['tamil']});
type Shot = {start: number; end: number; scene: string; text?: Localized};
type Cue = {start: number; end: number; words: {text: string; start: number; end: number}[]};
type Timeline = {locale: Locale; frames: number; voice?: string; preroll: number; shots: Shot[]; cues: Cue[]};

const Visual: React.FC<{shot: Shot; locale: Locale}> = ({shot, locale}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const Scene = scenes[shot.scene];
  if (!Scene) throw new Error(`Unknown scene: ${shot.scene}`);
  return <Scene frame={frame} duration={durationInFrames} locale={locale} text={shot.text} />;
};

const findActive = <T extends {start: number; end: number}>(items: T[], frame: number): T | undefined => {
  let left = 0;
  let right = items.length;
  while (left < right) {
    const middle = Math.floor((left + right) / 2);
    if (items[middle].start <= frame) left = middle + 1;
    else right = middle;
  }
  const item = items[left - 1];
  return item && frame < item.end ? item : undefined;
};

const Film: React.FC<Timeline> = ({locale, shots, cues, voice, preroll}) => {
  const frame = useCurrentFrame();
  const shot = findActive(shots, frame);
  const cue = findActive(cues, frame);
  const font = locale === 'ta' ? `${tamil.fontFamily}, ${inter.fontFamily}` : inter.fontFamily;
  return (
    <AbsoluteFill style={{background: '#17243c', fontFamily: font}}>
      {shot ? <Sequence key={shot.start} from={shot.start} durationInFrames={shot.end - shot.start}>
        <Visual shot={shot} locale={locale} />
      </Sequence> : <Card frame={0} duration={1} locale={locale} />}
      {cue && <div style={{position: 'absolute', bottom: 62, left: '10%', width: '80%', textAlign: 'center'}}>
        <span style={{background: '#141b2ce8', padding: '8px 20px', borderRadius: 8, fontSize: 48, lineHeight: 1.5,
          fontWeight: 700, color: '#fff', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>
          {cue.words.map((word, index) => <React.Fragment key={index}>
            {index > 0 ? ' ' : ''}<span style={{color: word.start <= frame && frame < word.end ? '#f4c692' : '#fff'}}>
              {word.text}
            </span>
          </React.Fragment>)}
        </span>
      </div>}
      {voice && <Sequence from={preroll}><Audio src={staticFile(voice)} /></Sequence>}
    </AbsoluteFill>
  );
};

const defaults: Timeline = {locale: 'en', frames: 90, preroll: 0, shots: [{start: 0, end: 90, scene: 'stage'}], cues: []};
const Root: React.FC = () => <Composition id="CodeAnimationLong" component={Film} width={1920} height={1080}
  fps={30} durationInFrames={defaults.frames} defaultProps={defaults}
  calculateMetadata={({props}) => ({durationInFrames: props.frames})} />;
registerRoot(Root);
