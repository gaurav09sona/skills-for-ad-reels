import React from 'react';
import {Audio, Composition, Sequence, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import film from './film.json';
import soundMix from './sound-mix.json';
import {CacheExample} from './CacheExample';
import {C, Popped, Stage} from './components';
import {ChapterShell} from './components/Scenes';
import {FigureRings, type Focus} from './components/FigureFocus';

type Beat = {
  id?: number;
  text: string;
  ttsText?: string;
  label: string;
  items: string[];
  frames: number;
  startFrame?: number;
  endFrame?: number;
  audio?: string;
  figure?: {file: string; width: number; height: number; focus: Focus};
};

type Chapter = {title: string; beats: Beat[]};

type FilmData = {
  title: string;
  fps?: number;
  example?: string;
  masterAudio?: string;
  masterAudioSha256?: string;
  chapters: Chapter[];
};

const data = film as FilmData;
const chapters: Chapter[] = data.chapters;
const length = (chapter: Chapter) => chapter.beats.reduce((n, b) => n + b.frames, 0);
const ranges = chapters.map((chapter, i) => {
  const startFrame = chapters.slice(0, i).reduce((n, ch) => n + length(ch), 0);
  return {startFrame, endFrame: startFrame + length(chapter)};
});

const masterTrack = (() => {
  const mixed = soundMix as {audio?: string; outputSha256?: string};
  if (mixed.audio) {
    return `${staticFile(mixed.audio)}?v=${(mixed.outputSha256 ?? '0').slice(0, 12)}`;
  }
  if (data.masterAudio) {
    return `${staticFile(data.masterAudio)}?v=${(data.masterAudioSha256 ?? '0').slice(0, 12)}`;
  }
  return null;
})();

// 每个新主题按章节内容替换为对应的机制动画场景。
function Scene({beat, step}: {beat: Beat; step: number}) {
  const frame = useCurrentFrame();
  if (data.example === 'prefix-cache') return <CacheExample step={step} />;
  if (beat.figure) {
    const fig = beat.figure;
    return (
      <FigureRings
        file={fig.file}
        imgW={fig.width}
        imgH={fig.height}
        start={0}
        end={beat.frames}
        rings={[[10, fig.focus, C.blue]]}
      />
    );
  }
  return (
    <div
      style={{
        position: 'absolute',
        inset: '180px 120px 205px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 66,
      }}
    >
      <div style={{fontSize: 82, fontWeight: 650, color: C.ink}}>{beat.label}</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
        {beat.items.map((item, i) => (
          <Popped key={i} frame={frame} delay={i * 5 + 2} style={{flex: '1 1 0'}}>
            <div
              style={{
                background: i === 0 ? C.blue : C.select,
                color: i === 0 ? 'white' : C.ink,
                borderBottom: `6px solid ${C.blue}`,
                padding: '38px 16px',
                fontSize: 48,
                textAlign: 'center',
              }}
            >
              {item}
            </div>
          </Popped>
        ))}
      </div>
    </div>
  );
}

function Segment({index}: {index: number}) {
  const frame = useCurrentFrame();
  const ch = chapters[index];
  const range = ranges[index];
  let at = 0;
  const beats = ch.beats.map((beat) => {
    const from = at;
    at += beat.frames;
    return {beat, from};
  });
  const active = beats.find(({from, beat}) => frame >= from && frame < from + beat.frames);
  const chapterAudio = masterTrack
    ? {src: masterTrack, startFrom: range.startFrame, endAt: range.endFrame}
    : undefined;

  return (
    <ChapterShell
      index={index}
      chapters={chapters.map((c) => c.title)}
      brand={data.title}
      progress={ranges}
      subtitle={active?.beat.text ?? ''}
      audio={chapterAudio}
    >
      {beats.map(({beat, from}, i) => (
        <Sequence key={from} from={from} durationInFrames={beat.frames}>
          <Scene beat={beat} step={index === 0 ? 0 : i + 1} />
          {!chapterAudio && beat.audio && <Audio src={staticFile(beat.audio)} />}
        </Sequence>
      ))}
    </ChapterShell>
  );
}

function Video() {
  return (
    <Stage>
      {chapters.map((ch, i) => (
        <Sequence key={i} from={ranges[i].startFrame} durationInFrames={length(ch)}>
          <Segment index={i} />
        </Sequence>
      ))}
    </Stage>
  );
}

export const fps = data.fps ?? 30;

function Root() {
  const size = {width: 1920, height: 1080, fps};
  return (
    <>
      <Composition id="Video" component={Video} {...size} durationInFrames={ranges[ranges.length - 1].endFrame} />
      {chapters.map((ch, i) => (
        <Composition
          key={i}
          id={'Chapter' + (i + 1)}
          component={Segment}
          defaultProps={{index: i}}
          {...size}
          durationInFrames={length(ch)}
        />
      ))}
    </>
  );
}

registerRoot(Root);
