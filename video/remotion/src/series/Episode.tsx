import { linearTiming, TransitionSeries } from "@remotion/transitions";
import React from "react";
import { AbsoluteFill } from "remotion";
import { circle, cover, curtain, pushIn, slide } from "../pro/transitions";
import { Preload } from "../ui";
import { Bg, Captions, Frame } from "./Chrome";
import { Grain } from "../pro/Grain";
import { Scene, Theme } from "./kit";
import { SCENES_A } from "./scenes/A";
import { SCENES_B } from "./scenes/B";
import { SCENES_C } from "./scenes/C";
import data from "./timelines.json";

const SCENES: Record<string, React.FC<any>> = { ...SCENES_A, ...SCENES_B, ...SCENES_C };
const TR: Record<string, () => any> = { slide, push: pushIn, cover, circle, curtain };

export type Ep = { slug: string; ep: number; theme: Theme; total: number; scenes: Scene[]; captions: { from: number; to: number; text: string }[] };
export const EPISODES = (data as any).videos as Record<string, Ep>;
export const T = (data as any).T as number;

export const Episode: React.FC<{ slug: string }> = ({ slug }) => {
  const ep = EPISODES[slug];
  const th = ep.theme;
  const timing = linearTiming({ durationInFrames: T });
  const items: React.ReactNode[] = [];
  ep.scenes.forEach((s, i) => {
    const Comp = SCENES[s.type];
    if (i > 0) items.push(<TransitionSeries.Transition key={`t${i}`} presentation={(TR[s.transition ?? "slide"] ?? slide)()} timing={timing} />);
    items.push(
      <TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}>
        <AbsoluteFill style={{ background: th.bg }}>
          <Comp s={s} th={th} ep={ep.ep} />
        </AbsoluteFill>
      </TransitionSeries.Sequence>,
    );
  });
  return (
    <AbsoluteFill style={{ background: th.bg }}>
      <Preload files={[]} />
      <Bg th={th} total={ep.total} />
      {/* own stacking context: a transition's zIndex can never rise above the header/captions */}
      <AbsoluteFill style={{ zIndex: 0, isolation: "isolate" }}>
        <TransitionSeries>{items}</TransitionSeries>
      </AbsoluteFill>
      <Frame th={th} ep={ep.ep} total={ep.total} />
      <Captions th={th} caps={ep.captions} />
      <Grain opacity={th.dark ? 0.035 : 0.05} />
    </AbsoluteFill>
  );
};
