import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { brand } from "./brand";
import { musicAt, roomAt } from "./mix";
import { PlateScene } from "./plate";
import { END_STILL_FROM, FPS, frames, sceneStarts, TRANSITION_FRAMES, VO_DELAY, voSeconds, voSpeech, type Scene, type VideoProps } from "./storyboard";
import { seam } from "./seams";
import { Caption, EndScene, PointScene, ScreenScene, TitleScene } from "./scenes";

const SceneView = ({ scene }: { scene: Scene }) => {
  switch (scene.kind) {
    case "title":
      return <TitleScene kicker={scene.kicker} headline={scene.headline} />;
    case "point":
      return <PointScene headline={scene.headline} keywords={scene.keywords} />;
    case "screen":
      return <ScreenScene headline={scene.headline} image={scene.image} label={scene.label} />;
    case "plate":
      return <PlateScene image={scene.image} move={scene.move} grade={scene.grade} overlay={scene.overlay} portrait={scene.portrait} />;
    case "end":
      return <EndScene cta={scene.cta} url={scene.url} fine={scene.fine} />;
  }
};

const voFrames = (scene: Scene) => (voSeconds[scene.id] ? Math.round(voSeconds[scene.id] * FPS) : undefined);

export const Video = ({ scenes, captions, music, room, stems = "mix" }: VideoProps) => {
  const starts = sceneStarts(scenes);
  const play = (stem: "music" | "vo" | "room") => stems === "mix" || stems === stem;
  return (
    <AbsoluteFill style={{ backgroundColor: brand.colors.screen }}>
      <TransitionSeries>
        {scenes.flatMap((scene, i) => [
          ...(i > 0 && scene.seam !== "cut"
            ? [
                <TransitionSeries.Transition
                  key={`t-${scene.id}`}
                  presentation={seam(scene.seam ?? "left")}
                  timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
                />,
              ]
            : []),
          <TransitionSeries.Sequence key={scene.id} name={scene.id} durationInFrames={frames(scene)}>
            <SceneView scene={scene} />
            {captions && (scene.caption ?? scene.vo) ? (
              <Caption
                text={scene.caption ?? scene.vo ?? ""}
                start={scene.voAt ?? VO_DELAY}
                lead={voSpeech[scene.id] ? Math.round(voSpeech[scene.id].lead * FPS) : 0}
                length={voSpeech[scene.id] ? Math.round(voSpeech[scene.id].speech * FPS) : voFrames(scene)}
                stillFrom={scene.kind === "end" ? END_STILL_FROM : undefined}
              />
            ) : null}
          </TransitionSeries.Sequence>,
        ])}
      </TransitionSeries>
      {music && play("music") ? <Audio src={staticFile(music)} volume={(f) => musicAt(scenes, f)} /> : null}
      {room && play("room") ? <Audio src={staticFile(room)} loop loopVolumeCurveBehavior="extend" volume={(f) => roomAt(scenes, f)} /> : null}
      {play("vo")
        ? scenes.map((scene, i) =>
            voFrames(scene) ? (
              <Sequence
                key={`vo-${scene.id}`}
                from={starts[i] + (scene.voAt ?? VO_DELAY)}
                durationInFrames={(voFrames(scene) ?? 0) + 6}
                layout="none"
              >
                <Audio src={staticFile(`vo/${scene.id}.wav`)} />
              </Sequence>
            ) : null,
          )
        : null}
    </AbsoluteFill>
  );
};
