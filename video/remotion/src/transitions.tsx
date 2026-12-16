import type { TransitionPresentation, TransitionPresentationComponentProps } from "@remotion/transitions";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import { clamp } from "./anim";

type P = Record<string, never>;
const pres = (component: React.FC<TransitionPresentationComponentProps<P>>): TransitionPresentation<P> => ({
  component,
  props: {} as P,
});

/** 1) Zoom through: exiting scene flies into the lens, entering lands from slightly large. */
const ZoomThrough: React.FC<TransitionPresentationComponentProps<P>> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  if (d === "exiting") {
    const e = Easing.bezier(0.7, 0, 0.84, 0)(p);
    return (
      <AbsoluteFill style={{ transform: `scale(${1 + e * 2.4})`, filter: `blur(${e * 24}px)`, opacity: 1 - interpolate(p, [0.45, 0.75], [0, 1], clamp) }}>
        {children}
      </AbsoluteFill>
    );
  }
  const e = Easing.bezier(0.16, 1, 0.3, 1)(interpolate(p, [0.4, 1], [0, 1], clamp));
  return (
    <AbsoluteFill style={{ transform: `scale(${1.35 - e * 0.35})`, filter: `blur(${(1 - e) * 18}px)`, opacity: interpolate(p, [0.4, 0.6], [0, 1], clamp) }}>
      {children}
    </AbsoluteFill>
  );
};
export const zoomThrough = () => pres(ZoomThrough);

/** 2) Whip: vertical smear, both scenes move together with blur peaking mid-move. */
const Whip: React.FC<TransitionPresentationComponentProps<P>> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  const e = Easing.bezier(0.83, 0, 0.17, 1)(p);
  const blur = Math.sin(p * Math.PI) * 28;
  const y = d === "exiting" ? -e * 1350 : (1 - e) * 1350;
  return (
    <AbsoluteFill style={{ transform: `translateY(${y}px) scaleY(${1 + Math.sin(p * Math.PI) * 0.12})`, filter: `blur(${blur}px)` }}>
      {children}
    </AbsoluteFill>
  );
};
export const whip = () => pres(Whip);

/** 3) Iris: entering scene opens as a circle from a point; exiting pushes back and darkens. */
const Iris: React.FC<TransitionPresentationComponentProps<P>> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  if (d === "exiting") {
    const e = Easing.bezier(0.65, 0, 0.35, 1)(p);
    return <AbsoluteFill style={{ transform: `scale(${1 - e * 0.12})`, filter: `brightness(${1 - e * 0.6}) blur(${e * 6}px)` }}>{children}</AbsoluteFill>;
  }
  const e = Easing.bezier(0.7, 0, 0.3, 1)(p);
  return (
    <AbsoluteFill style={{ clipPath: `circle(${e * 120}% at 50% 86%)` }}>
      {children}
    </AbsoluteFill>
  );
};
export const iris = () => pres(Iris);

/** 4) Glitch slice: RGB split + horizontal slice offsets, hard switch mid-way. */
const SLICES = [0.0, 0.11, 0.19, 0.34, 0.42, 0.57, 0.66, 0.8, 0.88, 1.0];
const OFFS = [60, -90, 140, -40, 110, -150, 70, -60, 120];
const Glitch: React.FC<TransitionPresentationComponentProps<P>> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  const visible = d === "exiting" ? p < 0.5 : p >= 0.5;
  if (!visible) return null;
  const amt = Math.sin(p * Math.PI); // 0 -> 1 -> 0
  return (
    <AbsoluteFill>
      {SLICES.slice(0, -1).map((top, i) => {
        const bottom = SLICES[i + 1];
        const x = OFFS[i] * amt * (d === "exiting" ? 1 : -1);
        return (
          <AbsoluteFill
            key={i}
            style={{
              clipPath: `inset(${top * 100}% 0 ${(1 - bottom) * 100}% 0)`,
              transform: `translateX(${x}px)`,
              filter: `drop-shadow(${8 * amt}px 0 0 rgba(255,43,214,0.8)) drop-shadow(${-8 * amt}px 0 0 rgba(0,240,255,0.8))`,
            }}
          >
            {children}
          </AbsoluteFill>
        );
      })}
    </AbsoluteFill>
  );
};
export const glitch = () => pres(Glitch);

/** 5) Light leak push: exiting slides left with blur, entering pushes in from right, warm leak on top (overlay in Main). */
const Push: React.FC<TransitionPresentationComponentProps<P>> = ({ children, presentationDirection: d, presentationProgress: p }) => {
  const e = Easing.bezier(0.83, 0, 0.17, 1)(p);
  const blur = Math.sin(p * Math.PI) * 20;
  const x = d === "exiting" ? -e * 700 : (1 - e) * 1080;
  return (
    <AbsoluteFill style={{ transform: `translateX(${x}px) rotate(${d === "exiting" ? -e * 4 : (1 - e) * 4}deg)`, filter: `blur(${blur}px)`, opacity: d === "exiting" ? 1 - e : 1 }}>
      {children}
    </AbsoluteFill>
  );
};
export const push = () => pres(Push);
