import { interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../anim";
import "../pro/theme"; // loads Inter + Instrument Serif
import { PF } from "../pro/theme";

export type Theme = { bg: string; ink: string; muted: string; card: string; line: string; accent: string; accentSoft: string; dark: boolean };
export type Line = { id: string; at: number; dur: number; caption: string };
export type Scene = { type: string; dur: number; transition?: string; props: any; lines: Line[]; beats: Record<string, number> };
export type SP = { s: Scene; th: Theme; ep: number };

export { clamp, ease, pop, tween, PF };

export const useF = () => useCurrentFrame();

/** "text with *accent* words" → serif italic accent spans */
export const Rich: React.FC<{ text: string; th: Theme; serifScale?: number }> = ({ text, th, serifScale = 1.12 }) => (
  <>
    {text.split("*").map((part, i) =>
      i % 2 ? (
        <span key={i} style={{ fontFamily: PF.serif, fontStyle: "italic", fontWeight: 400, color: th.accent, fontSize: `${serifScale}em`, letterSpacing: "-0.01em" }}>{part}</span>
      ) : (
        <span key={i}>{part}</span>
      ),
    )}
  </>
);

export type Tok = { w: string; acc: boolean; tail?: string };
/** Split "*accent*" text into words; punctuation right after an accent sticks to it. */
export const tokenize = (text: string): Tok[] => {
  const out: Tok[] = [];
  text.split("*").forEach((part, i) => {
    const acc = i % 2 === 1;
    let rest = part;
    if (!acc && out.length && /^[.,!?:;…]/.test(rest)) {
      const m = rest.match(/^[.,!?:;…]+/)![0];
      out[out.length - 1].tail = (out[out.length - 1].tail ?? "") + m;
      rest = rest.slice(m.length);
    }
    rest.split(" ").filter(Boolean).forEach((w) => out.push({ w, acc }));
  });
  return out;
};

/** Words rise one by one out of a mask, starting at frame `at` */
export const RiseWords: React.FC<{ text: string; f: number; at: number; th: Theme; size: number; weight?: number; stagger?: number; color?: string; lh?: number }> = ({ text, f, at, th, size, weight = 800, stagger = 2.2, color, lh = 1.02 }) => {
  // keep *accent* groups together
  const tokens = tokenize(text);
  return (
    <div style={{ fontFamily: PF.sans, fontWeight: weight, fontSize: size, lineHeight: lh, letterSpacing: "-0.045em", color: color ?? th.ink }}>
      {tokens.map((t, i) => {
        const p = tween(f, at + i * stagger, at + i * stagger + 13, 0, 1, ease.out);
        return (
          <span key={i} style={{ display: "inline-block", overflow: "hidden", verticalAlign: "bottom", paddingBottom: "0.12em", marginBottom: "-0.12em", marginRight: "0.24em" }}>
            <span style={{ display: "inline-block", transform: `translateY(${(1 - p) * 105}%)` }}>
              <span style={t.acc ? { fontFamily: PF.serif, fontStyle: "italic", fontWeight: 400, color: th.accent, fontSize: "1.12em", letterSpacing: "-0.01em" } : undefined}>{t.w}</span>
              {t.tail ? <span>{t.tail}</span> : null}
            </span>
          </span>
        );
      })}
    </div>
  );
};

export const fade = (f: number, at: number, dist = 26, dur = 14) => {
  const p = tween(f, at, at + dur, 0, 1, ease.out);
  return { opacity: interpolate(p, [0, 0.6], [0, 1], clamp), transform: `translateY(${(1 - p) * dist}px)` };
};

export const Tag: React.FC<{ text: string; th: Theme; f: number; at?: number }> = ({ text, th, f, at = 0 }) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "10px 18px", borderRadius: 999, background: th.accentSoft, color: th.accent, fontFamily: PF.sans, fontWeight: 700, fontSize: 26, letterSpacing: "0.06em", textTransform: "uppercase", ...fade(f, at, 14, 12) }}>
    <span style={{ width: 9, height: 9, borderRadius: 9, background: th.accent }} />
    {text}
  </div>
);

export const Card: React.FC<{ th: Theme; style?: React.CSSProperties; children: React.ReactNode }> = ({ th, style, children }) => (
  <div style={{ background: th.card, border: `1px solid ${th.line}`, borderRadius: 28, boxShadow: th.dark ? "0 30px 60px rgba(0,0,0,0.35)" : "0 1px 2px rgba(17,17,19,0.04), 0 18px 40px rgba(17,17,19,0.08)", ...style }}>{children}</div>
);

/** Lucide-style stroke icons drawn by pathLength */
export const IC: Record<string, string[]> = {
  spark: ["M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"],
  alert: ["M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z", "M12 9v4", "M12 17h.01"],
  brain: ["M9.5 2A2.5 2.5 0 0 1 12 4.5v15a2.5 2.5 0 0 1-4.96.44 2.5 2.5 0 0 1-2.96-3.08 3 3 0 0 1-.34-5.58 2.5 2.5 0 0 1 1.32-4.24 2.5 2.5 0 0 1 1.98-3A2.5 2.5 0 0 1 9.5 2z", "M14.5 2A2.5 2.5 0 0 0 12 4.5v15a2.5 2.5 0 0 0 4.96.44 2.5 2.5 0 0 0 2.96-3.08 3 3 0 0 0 .34-5.58 2.5 2.5 0 0 0-1.32-4.24 2.5 2.5 0 0 0-1.98-3A2.5 2.5 0 0 0 14.5 2z"],
  book: ["M4 19.5A2.5 2.5 0 0 1 6.5 17H20", "M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z", "M9 7h7", "M9 11h5"],
  check: ["M20 6 9 17l-5-5"],
  x: ["M18 6 6 18", "M6 6l12 12"],
  lock: ["M5 11h14v10H5z", "M8 11V7a4 4 0 0 1 8 0v4"],
  funnel: ["M3 4h18l-7 8.5V19l-4 2v-8.5z"],
  chart: ["M3 3v18h18", "M7 15l4-4 3 3 6-6"],
  chat: ["M7.9 20A9 9 0 1 0 4 16.1L2 22Z"],
  flow: ["M6 3v12", "M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6z", "M6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6z", "M18 9a9 9 0 0 1-9 9"],
  doc: ["M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z", "M14 2v6h6", "M8 13h8", "M8 17h6"],
  user: ["M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2", "M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z"],
  bot: ["M12 8V4H8", "M4 8h16v12H4z", "M2 14h2", "M20 14h2", "M15 13v2", "M9 13v2"],
  zap: ["M13 2 3 14h9l-1 8 10-12h-9l1-8z"],
  shield: ["M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"],
  db: ["M12 2c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3z", "M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5", "M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"],
  eye: ["M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z", "M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"],
  target: ["M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z", "M12 18a6 6 0 1 0 0-12 6 6 0 0 0 0 12z", "M12 14a2 2 0 1 0 0-4 2 2 0 0 0 0 4z"],
};

export const Ico: React.FC<{ name: string; p?: number; size: number; color: string; w?: number }> = ({ name, p = 1, size, color, w = 1.9 }) => {
  const paths = IC[name] ?? IC.spark;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none">
      {paths.map((d, i) => (
        <path key={i} d={d} pathLength={1} stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={1} strokeDashoffset={1 - Math.min(1, Math.max(0, p * paths.length - i * 0.6))} />
      ))}
    </svg>
  );
};

/** stamp-like entrance: big → settle, with a small shake */
export const stamp = (f: number, at: number) => {
  const s = pop(f, at, 9, 0.5);
  const shake = f >= at && f < at + 8 ? Math.sin((f - at) * 2.6) * (8 - (f - at)) * 0.8 : 0;
  return { opacity: tween(f, at, at + 3, 0, 1), transform: `scale(${2 - s}) rotate(${-8 + shake}deg)` };
};
