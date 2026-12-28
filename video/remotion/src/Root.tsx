import { Composition } from "remotion";
import { Main, MAIN_DURATION } from "./Main";
import { MainPro, PRO_DURATION } from "./pro/MainPro";
import { FPS, H, W } from "./theme";
import "./pro/theme";
import { Episode, EPISODES } from "./series/Episode";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Main" component={Main} durationInFrames={MAIN_DURATION} fps={FPS} width={W} height={H} />
    <Composition id="MainPro" component={MainPro} durationInFrames={PRO_DURATION} fps={FPS} width={W} height={H} />
    {Object.values(EPISODES).map((e) => (
      <Composition key={e.slug} id={e.slug} component={Episode} defaultProps={{ slug: e.slug }} durationInFrames={e.total} fps={FPS} width={W} height={H} />
    ))}
  </>
);
