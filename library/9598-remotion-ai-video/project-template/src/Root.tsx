import React from "react";
import {Composition} from "remotion";
import {CodexNovelHorizontal} from "./compositions/CodexNovel";
import {CodexSkillGuideHorizontal} from "./compositions/SkillGuide";
import {TOTAL_FRAMES} from "./data/novelBeats";
import {SKILL_GUIDE_TOTAL_FRAMES} from "./data/skillGuideBeats";
import {CodexThreeDesignSkillsHorizontal} from "./compositions/CodexThreeDesignSkillsHorizontal";
import {CODEX_THREE_DESIGN_SKILLS_TOTAL_FRAMES} from "./data/codex-three-design-skillsBeats";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="CodexNovelHorizontal" component={CodexNovelHorizontal} durationInFrames={TOTAL_FRAMES} fps={30} width={1920} height={1080}/>
    <Composition id="CodexSkillGuideHorizontal" component={CodexSkillGuideHorizontal} durationInFrames={SKILL_GUIDE_TOTAL_FRAMES} fps={30} width={1920} height={1080}/>
      <Composition id="CodexThreeDesignSkillsHorizontal" component={CodexThreeDesignSkillsHorizontal} durationInFrames={CODEX_THREE_DESIGN_SKILLS_TOTAL_FRAMES} fps={30} width={1920} height={1080}/>
  </>
);
