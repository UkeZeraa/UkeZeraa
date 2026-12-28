import type { TransitionPresentation, TransitionPresentationComponentProps } from "@remotion/transitions";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import { clamp } from "../anim";

type P = Record<string, never>;
type Props = TransitionPresentationComponentProps<P>;
const pres = (component: React.FC<Props>): TransitionPresentation<P> => ({ component, props: {} as P });
const io = Easing.bezier(0.76, 0, 0.24, 1);
const out = Easing.bezier(0.16, 1, 0.3, 1);

/** Curtain: the outgoing frame lifts away like a sheet, the next one settles from slightly large. */
const Curtain: React.FC<Props> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  if (d === "exiting") {
    const e = io(p);
    return <AbsoluteFill style={{ zIndex: p > 0 && p < 1 ? 2 : undefined, transform: `translateY(${-e * 100}%)`, boxShadow: "0 40px 80px rgba(0,0,0,0.25)" }}>{children}</AbsoluteFill>;
  }
  const e = out(p);
  return <AbsoluteFill style={{ transform: `scale(${1.08 - e * 0.08})`, filter: `blur(${(1 - e) * 6}px)` }}>{children}</AbsoluteFill>;
};
export const curtain = () => pres(Curtain);

/** Push-in: the camera dives forward through the frame; the next frame resolves from depth. */
const PushIn: React.FC<Props> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  if (d === "exiting") {
    const e = Easing.bezier(0.7, 0, 0.84, 0)(p);
    return <AbsoluteFill style={{ transform: `scale(${1 + e * 0.9})`, filter: `blur(${e * 12}px)`, opacity: 1 - interpolate(p, [0.4, 0.7], [0, 1], clamp) }}>{children}</AbsoluteFill>;
  }
  const e = out(interpolate(p, [0.35, 1], [0, 1], clamp));
  return <AbsoluteFill style={{ transform: `scale(${0.9 + e * 0.1})`, opacity: interpolate(p, [0.35, 0.6], [0, 1], clamp), filter: `blur(${(1 - e) * 8}px)` }}>{children}</AbsoluteFill>;
};
export const pushIn = () => pres(PushIn);

/** Slide: both frames travel together horizontally with directional blur at peak speed. */
const Slide: React.FC<Props> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  const e = io(p);
  const x = d === "exiting" ? -e * 1080 : (1 - e) * 1080;
  const blur = Math.sin(p * Math.PI) * 10;
  return <AbsoluteFill style={{ transform: `translateX(${x}px)`, filter: `blur(${blur}px)` }}>{children}</AbsoluteFill>;
};
export const slide = () => pres(Slide);

/** Cover: the next frame slides up over the current one, which recedes. */
const Cover: React.FC<Props> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  const e = io(p);
  if (d === "exiting") {
    return <AbsoluteFill style={{ transform: `scale(${1 - e * 0.08})`, filter: `brightness(${1 - e * 0.25})`, borderRadius: e * 40, overflow: "hidden" }}>{children}</AbsoluteFill>;
  }
  return (
    <AbsoluteFill style={{ zIndex: p > 0 && p < 1 ? 2 : undefined, transform: `translateY(${(1 - e) * 100}%)`, borderRadius: (1 - e) * 48, overflow: "hidden", boxShadow: "0 -30px 60px rgba(0,0,0,0.12)" }}>
      {children}
    </AbsoluteFill>
  );
};
export const cover = () => pres(Cover);

/** Circle reveal from the centre (used to drop into the dark closing frame). */
const Circle: React.FC<Props> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  if (d === "exiting") {
    const e = io(p);
    return <AbsoluteFill style={{ transform: `scale(${1 - e * 0.05})` }}>{children}</AbsoluteFill>;
  }
  const e = Easing.bezier(0.65, 0, 0.35, 1)(p);
  return <AbsoluteFill style={{ clipPath: `circle(${e * 90}% at 50% 50%)` }}>{children}</AbsoluteFill>;
};
export const circle = () => pres(Circle);
