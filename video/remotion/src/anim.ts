import { Easing, interpolate, spring } from "remotion";
import { FPS } from "./theme";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const ease = {
  out: Easing.bezier(0.16, 1, 0.3, 1), // expo.out-ish: arrive slow
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  in: Easing.bezier(0.7, 0, 0.84, 0),
};

export const tween = (f: number, from: number, to: number, a: number, b: number, e = ease.out) =>
  interpolate(f, [from, to], [a, b], { ...clamp, easing: e });

/** Premium spring (damping ratio ~0.75) */
export const pop = (f: number, delay = 0, damping = 14, mass = 0.7) =>
  spring({ frame: f - delay, fps: FPS, config: { damping, mass, stiffness: 170 } });

/** blur-in helper for words: returns {opacity, filter} */
export const blurIn = (f: number, start: number, dur = 5, px = 10) => {
  const p = tween(f, start, start + dur, 0, 1);
  return { opacity: p, filter: `blur(${(1 - p) * px}px)` };
};
