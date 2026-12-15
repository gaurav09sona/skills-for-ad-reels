import React from 'react';
import {Composition} from 'remotion';
import {
  IdiomShouZhuDaiTu,
  IDIOM_SHOU_ZHU_DAI_TU_DURATION,
} from './examples/IdiomShouZhuDaiTu';
import {PoemJiangXue, POEM_JIANG_XUE_DURATION} from './examples/PoemJiangXue';

// examples/ 里是用本风格资产库做出来的演示片，这里各注册一个 <Composition />。
// 你按 SKILL.md 做自己的新片时，在 examples/ 加一个文件，然后在这里再加一个 <Composition />。
export const Root: React.FC = () => {
  return (
    <>
      <Composition
        id="IdiomShouZhuDaiTu"
        component={IdiomShouZhuDaiTu}
        durationInFrames={IDIOM_SHOU_ZHU_DAI_TU_DURATION}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="PoemJiangXue"
        component={PoemJiangXue}
        durationInFrames={POEM_JIANG_XUE_DURATION}
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};
