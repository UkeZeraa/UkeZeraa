import { interpolate } from "remotion";
import { clamp, ease, tween } from "../anim";
import { P, PF } from "./theme";

/** A line that rises out of a mask (the most common modern title reveal). */
export const MaskLine: React.FC<{ f: number; at: number; children: React.ReactNode; style?: React.CSSProperties; out?: number }> = ({ f, at, children, style, out }) => {
  const inP = tween(f, at, at + 14, 0, 1, ease.out);
  const outP = out !== undefined ? tween(f, out, out + 9, 0, 1, ease.in) : 0;
  const y = (1 - inP) * 110 - outP * 110;
  return (
    <span style={{ display: "block", overflow: "hidden", paddingBottom: "0.08em", marginBottom: "-0.08em" }}>
      <span style={{ display: "inline-block", transform: `translateY(${y}%)`, ...style }}>{children}</span>
    </span>
  );
};

export const Serif: React.FC<{ children: React.ReactNode; color?: string; size?: number }> = ({ children, color = P.green, size }) => (
  <span style={{ fontFamily: PF.serif, fontStyle: "italic", fontWeight: 400, letterSpacing: "-0.01em", color, fontSize: size ? size : "1.16em", lineHeight: 0.95 }}>{children}</span>
);

export const Eyebrow: React.FC<{ f: number; at?: number; children: React.ReactNode; color?: string }> = ({ f, at = 0, children, color = P.ink3 }) => {
  const p = tween(f, at, at + 12, 0, 1);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 16, opacity: p }}>
      <div style={{ width: 44 * p, height: 2, background: P.green }} />
      <span style={{ fontFamily: PF.sans, fontWeight: 600, fontSize: 28, letterSpacing: "0.14em", textTransform: "uppercase", color }}>{children}</span>
    </div>
  );
};

export const fadeUp = (f: number, at: number, dist = 24, dur = 14) => {
  const p = tween(f, at, at + dur, 0, 1, ease.out);
  return { opacity: interpolate(p, [0, 0.6], [0, 1], clamp), transform: `translateY(${(1 - p) * dist}px)` };
};
