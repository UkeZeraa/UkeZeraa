import { Composition } from "remotion";
import { Main, MAIN_DURATION } from "./Main";
import { FPS, H, W } from "./theme";

export const RemotionRoot: React.FC = () => (
  <Composition id="Main" component={Main} durationInFrames={MAIN_DURATION} fps={FPS} width={W} height={H} />
);
