import { Composition } from "remotion";
import { Main, MAIN_DURATION } from "./Main";
import { MainPro, PRO_DURATION } from "./pro/MainPro";
import { FPS, H, W } from "./theme";
import "./pro/theme";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Main" component={Main} durationInFrames={MAIN_DURATION} fps={FPS} width={W} height={H} />
    <Composition id="MainPro" component={MainPro} durationInFrames={PRO_DURATION} fps={FPS} width={W} height={H} />
  </>
);
