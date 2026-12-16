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

/** SVG path drawn by stroke (lucide-style 24×24 icons). p: 0..1 */
export const Stroke: React.FC<{ paths: string[]; p: number; size: number; color: string; width?: number; style?: React.CSSProperties }> = ({ paths, p, size, color, width = 1.8, style }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={style}>
    {paths.map((d, i) => (
      <path key={i} d={d} pathLength={1} stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={1} strokeDashoffset={1 - Math.min(1, Math.max(0, p * paths.length - i * 0.6))} />
    ))}
  </svg>
);

export const ICONS = {
  chat: ["M7.9 20A9 9 0 1 0 4 16.1L2 22Z"],
  calendar: ["M8 2v4", "M16 2v4", "M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z", "M3 10h18"],
  trend: ["M22 7 13.5 15.5 8.5 10.5 2 17", "M16 7h6v6"],
  bell: ["M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9", "M10.3 21a1.94 1.94 0 0 0 3.4 0"],
  check: ["M20 6 9 17l-5-5"],
  spark: ["M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"],
  user: ["M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2", "M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z"],
};

/** Characters typed out between frames a and b */
export const typed = (text: string, f: number, a: number, b: number) => {
  const n = Math.round(interpolate(f, [a, b], [0, text.length], clamp));
  return text.slice(0, n);
};

/** Pointer cursor with a press state (0..1) */
export const Cursor: React.FC<{ x: number; y: number; press: number; opacity?: number; dark?: boolean }> = ({ x, y, press, opacity = 1, dark }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity, transform: `scale(${1 - press * 0.15})`, transformOrigin: "0 0", zIndex: 20 }}>
    <svg width="54" height="54" viewBox="0 0 24 24">
      <path d="M4.04 3.04a.75.75 0 0 1 .98-.98l15.04 6.02a.75.75 0 0 1-.06 1.41l-6.2 1.9a.75.75 0 0 0-.5.5l-1.9 6.2a.75.75 0 0 1-1.41.06z" fill={dark ? "#fff" : P.ink} stroke={dark ? P.ink : "#fff"} strokeWidth={1.4} />
    </svg>
  </div>
);

/** Expanding tap ripple, t = frames since the tap */
export const Ripple: React.FC<{ x: number; y: number; t: number; color?: string; size?: number }> = ({ x, y, t, color = P.green, size = 120 }) => {
  if (t < 0 || t > 18) return null;
  const p = tween(t, 0, 18, 0, 1, ease.out);
  return <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: 999, border: `3px solid ${color}`, transform: `scale(${0.2 + p})`, opacity: 1 - p, zIndex: 19 }} />;
};
