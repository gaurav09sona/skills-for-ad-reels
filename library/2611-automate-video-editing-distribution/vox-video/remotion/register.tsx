import React from 'react';
import { Composition } from 'remotion';
import { StarterScene, STARTER_FRAMES } from './StarterScene';
import { TextureSwatches } from './TextureSwatches';

/**
 * The skill's own compositions, pre-registered with the right dimensions.
 *
 * Drop ONE line into your Root and both are renderable:
 *
 *   import { VoxCompositions } from './vox/register';
 *   ...
 *   <><VoxCompositions />{/* your own compositions *}</>
 *
 * This exists so the install check has nothing you can get wrong. Registering a
 * composition by hand means typing six props, and if you fumble the fps or the
 * duration the starter renders incorrectly — at which point you cannot tell
 * whether you mistyped or the package is broken. A check that can fail for
 * reasons other than the thing it checks is not a check.
 *
 * `scanSrc` puts your own paper scan in the swatch sheet's last panel, next to
 * the six procedural stocks. Leave it off and everything still renders with no
 * assets at all.
 */
export const VoxCompositions: React.FC<{ scanSrc?: string }> = ({ scanSrc }) => (
  <>
    <Composition
      id="StarterScene"
      component={StarterScene}
      durationInFrames={STARTER_FRAMES}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="TextureSwatches"
      component={TextureSwatches}
      durationInFrames={1}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{ scanSrc }}
    />
  </>
);
