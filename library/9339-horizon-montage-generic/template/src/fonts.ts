import {useEffect, useState} from 'react';
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

export const SERIF = 'Newsreader';
export const SERIF_WEIGHT = 450;

// @remotion/fonts holds the render (delayRender) until the face is ready, in every tab.
export const fontReady: Promise<void> = loadFont({
  family: SERIF,
  url: staticFile('fonts/Newsreader.ttf'),
  weight: '200 800',
}).catch((err) => console.error('font failed', err));

// Re-render once the face is in, so canvas measurements use the real metrics.
export const useFontReady = () => {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    fontReady.then(() => setReady(true));
  }, []);
  return ready;
};

let ctx: CanvasRenderingContext2D | null = null;
export const advance = (text: string, size: number) => {
  ctx = ctx ?? document.createElement('canvas').getContext('2d');
  if (!ctx) return 0;
  ctx.font = `${SERIF_WEIGHT} ${size}px ${SERIF}`;
  return ctx.measureText(text).width;
};
