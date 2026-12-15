import { Composition } from "remotion";
import { Video } from "./Video";
import { demo, FPS, totalFrames, type VideoProps } from "./storyboard";

const formats = [
  { id: "Landscape", width: 1920, height: 1080 },
  { id: "Portrait", width: 1080, height: 1920 },
  { id: "Square", width: 1080, height: 1080 },
];

export const RemotionRoot = () => (
  <>
    {formats.map((f) => (
      <Composition
        key={f.id}
        id={f.id}
        component={Video}
        fps={FPS}
        width={f.width}
        height={f.height}
        durationInFrames={totalFrames(demo.scenes)}
        defaultProps={demo}
        calculateMetadata={({ props }: { props: VideoProps }) => ({
          durationInFrames: totalFrames(props.scenes),
        })}
      />
    ))}
  </>
);
