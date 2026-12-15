import {Composition} from "remotion";
import {ANARA_DURATION, AnaraFilm} from "./compositions/AnaraFilm";
import {BLANKETXA_DURATION, BlanketXAFilm} from "./compositions/BlanketXAFilm";
import {LAUNCH_DURATION, LaunchTrailer} from "./compositions/LaunchTrailer";
import {LIVEKIT_DURATION, LiveKitFilm} from "./compositions/LiveKitFilm";
import {OURA_RING_DURATION, OuraRingFilm} from "./compositions/OuraRingFilm";
import {RORK_DURATION, RorkFilm} from "./compositions/RorkFilm";
import {SYNC_LABS_DURATION, SyncLabsFilm} from "./compositions/SyncLabsFilm";
import {YC_COHORT_DURATION, YCCohortFilm} from "./compositions/YCCohortFilm";
import {FPS, SIZE} from "./tokens";

export const ShowcaseRoot: React.FC = () => (
  <>
    <Composition id="LaunchTrailer" component={LaunchTrailer} durationInFrames={LAUNCH_DURATION} fps={FPS} {...SIZE} />
    <Composition id="LiveKitFilm" component={LiveKitFilm} durationInFrames={LIVEKIT_DURATION} fps={FPS} {...SIZE} />
    <Composition id="RorkFilm" component={RorkFilm} durationInFrames={RORK_DURATION} fps={FPS} {...SIZE} />
    <Composition id="AnaraFilm" component={AnaraFilm} durationInFrames={ANARA_DURATION} fps={FPS} {...SIZE} />
    <Composition id="SyncLabsFilm" component={SyncLabsFilm} durationInFrames={SYNC_LABS_DURATION} fps={FPS} {...SIZE} />
    <Composition id="YCCohortFilm" component={YCCohortFilm} durationInFrames={YC_COHORT_DURATION} fps={FPS} {...SIZE} />
    <Composition id="OuraFilm" component={OuraRingFilm} durationInFrames={OURA_RING_DURATION} fps={FPS} {...SIZE} />
    <Composition id="BlanketXAFilm" component={BlanketXAFilm} durationInFrames={BLANKETXA_DURATION} fps={FPS} {...SIZE} />
  </>
);
