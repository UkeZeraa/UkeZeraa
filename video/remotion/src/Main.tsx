import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp } from "./anim";
import { Background } from "./Background";
import { S1Title } from "./scenes/S1Title";
import { S2Chat } from "./scenes/S2Chat";
import { S3Flow } from "./scenes/S3Flow";
import { S4Services } from "./scenes/S4Services";
import { S5Proof } from "./scenes/S5Proof";
import { S6CTA } from "./scenes/S6CTA";
import { glitch, iris, push, whip, zoomThrough } from "./transitions";
import { C } from "./theme";
import { Preload } from "./ui";

export const SCENES = [105, 225, 180, 165, 105, 135];
export const T = 16;
export const MAIN_DURATION = SCENES.reduce((a, b) => a + b, 0) - T * (SCENES.length - 1);

// frame where each transition is at its midpoint (used for flashes and SFX)
export const CUTS = SCENES.slice(0, -1).map((_, i) => SCENES.slice(0, i + 1).reduce((a, b) => a + b, 0) - T * (i + 1) + T / 2);

const timing = linearTiming({ durationInFrames: T });

/** White flash + warm light leak at every seam */
const SeamFX: React.FC = () => {
  const f = useCurrentFrame();
  let flash = 0;
  let leak = 0;
  CUTS.forEach((c, i) => {
    flash = Math.max(flash, interpolate(f, [c - 2, c, c + 6], [0, i === 3 ? 0.14 : 0.08, 0], clamp));
    leak = Math.max(leak, interpolate(f, [c - 8, c, c + 12], [0, 1, 0], clamp));
  });
  return (
    <>
      <AbsoluteFill style={{ background: "#fff", opacity: flash, mixBlendMode: "screen" }} />
      <AbsoluteFill
        style={{
          opacity: leak * 0.4,
          mixBlendMode: "screen",
          background: `radial-gradient(700px 500px at 100% 0%, ${C.magenta}, rgba(0,0,0,0) 70%), radial-gradient(600px 500px at 0% 100%, ${C.cyan}aa, rgba(0,0,0,0) 70%)`,
        }}
      />
    </>
  );
};

/** Subtle film grain + scanlines for a broadcast finish (deterministic) */
const Finish: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        opacity: 0.07,
        backgroundImage: "repeating-linear-gradient(0deg, rgba(255,255,255,0.6) 0px, rgba(255,255,255,0.6) 1px, transparent 1px, transparent 4px)",
        backgroundPosition: `0 ${(f * 3) % 4}px`,
      }}
    />
  );
};

export const Main: React.FC = () => (
  <AbsoluteFill style={{ background: C.ink }}>
    <Preload files={["si-whatsapp.svg", "lu-bot.svg", "lu-calendar-days.svg", "lu-check.svg", "lu-sparkles.svg", "lu-layout-dashboard.svg", "lu-globe.svg"]} />
    <Background />
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={SCENES[0]}>
        <S1Title />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={zoomThrough()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[1]}>
        <S2Chat />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={whip()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[2]}>
        <S3Flow />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={iris()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[3]}>
        <S4Services />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={glitch()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[4]}>
        <S5Proof />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={push()} timing={timing} />
      <TransitionSeries.Sequence durationInFrames={SCENES[5]}>
        <S6CTA />
      </TransitionSeries.Sequence>
    </TransitionSeries>
    <SeamFX />
    <Finish />
  </AbsoluteFill>
);
