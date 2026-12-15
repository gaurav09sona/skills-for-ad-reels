import {Composition} from 'remotion';
import {Reel} from './Reel';
import {TOTAL} from './cut';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={30} width={1080} height={1920} />
  );
};
