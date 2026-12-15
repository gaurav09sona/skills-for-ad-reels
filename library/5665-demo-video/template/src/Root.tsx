import { Composition, Folder } from "remotion";
import { FPS, getSectionFrames, HEIGHT, WIDTH } from "./timeline";
import { getTotalFrames, SectionView, TIMELINE, Video } from "./Video";

/** The full video, plus one composition per section so each can be previewed alone. */
export const Root = () => (
  <>
    <Composition id="Demo" component={Video} durationInFrames={getTotalFrames()} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Folder name="Sections">
      {TIMELINE.sections.map((section) => (
        <Composition
          key={section.id}
          id={`section-${section.id}`}
          component={SectionView}
          defaultProps={{ section }}
          durationInFrames={getSectionFrames(section)}
          fps={FPS}
          width={WIDTH}
          height={HEIGHT}
        />
      ))}
    </Folder>
  </>
);
