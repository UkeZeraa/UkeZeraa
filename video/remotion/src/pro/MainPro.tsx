import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { AbsoluteFill } from "remotion";
import { MAIN_DURATION, SCENES, T } from "../Main";
import { Preload } from "../ui";
import { Grain } from "./Grain";
import { P1Title } from "./scenes/P1Title";
import { P2Chat } from "./scenes/P2Chat";
import { P3Flow } from "./scenes/P3Flow";
import { P4Services } from "./scenes/P4Services";
import { P5Proof } from "./scenes/P5Proof";
import { P6CTA } from "./scenes/P6CTA";
import { P } from "./theme";
import { circle, cover, curtain, pushIn, slide } from "./transitions";

// Same scene lengths and seams as the synthwave cut, so the soundtrack events line up.
export const PRO_DURATION = MAIN_DURATION;
const timing = linearTiming({ durationInFrames: T });

export const MainPro: React.FC = () => (
  <AbsoluteFill style={{ background: P.paper }}>
    <Preload files={["si-whatsapp.svg", "lu-bot.svg", "lu-calendar-days.svg", "lu-sparkles.svg", "lu-layout-dashboard.svg", "lu-globe.svg"]} />
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={SCENES[0]}>
        <P1Title />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={curtain()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[1]}>
        <AbsoluteFill style={{ background: P.paper }}>
          <P2Chat />
        </AbsoluteFill>
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={pushIn()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[2]}>
        <P3Flow />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[3]}>
        <P4Services />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={cover()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[4]}>
        <P5Proof />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={circle()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[5]}>
        <P6CTA />
      </TransitionSeries.Sequence>
    </TransitionSeries>
    <Grain opacity={0.05} />
  </AbsoluteFill>
);
