import { AbsoluteFill, useCurrentFrame } from "remotion";
import { blurIn, pop, tween, ease } from "../anim";
import { C, F } from "../theme";
import { Kicker } from "../ui";

const SLAMS: [string, string, number][] = [
  ["ATENDE.", C.text, 14],
  ["AGENDA.", C.cyan, 24],
  ["VENDE.", C.magenta, 34],
];

export const S1Title: React.FC = () => {
  const f = useCurrentFrame();
  // continuity: the cyan core from the HyperFrames hook bursts into a shockwave
  const ring = tween(f, 0, 22, 0, 1);
  const core = tween(f, 0, 10, 1, 0, ease.in);
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          left: 540,
          top: 675,
          width: 26,
          height: 26,
          margin: -13,
          borderRadius: 99,
          background: C.cyan,
          transform: `scale(${1 + (1 - core) * 3})`,
          opacity: core,
          boxShadow: "0 0 30px 10px rgba(0,240,255,0.7), 0 0 120px 40px rgba(0,240,255,0.25)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 540,
          top: 675,
          width: 1800,
          height: 1800,
          margin: -900,
          borderRadius: 9999,
          border: `${(1 - ring) * 40 + 2}px solid ${C.cyan}`,
          transform: `scale(${ring})`,
          opacity: 1 - ring,
          boxShadow: `0 0 80px ${C.cyan}`,
        }}
      />

      <div style={{ position: "absolute", left: 90, right: 90, top: 150 }}>
        <Kicker f={f} at={6}>AGENTE DE IA · WHATSAPP</Kicker>
      </div>

      <div style={{ position: "absolute", left: 90, top: 300 }}>
        {SLAMS.map(([w, col, at], i) => {
          const s = pop(f, at, 12, 0.6);
          const o = tween(f, at, at + 3, 0, 1);
          return (
            <div
              key={w}
              style={{
                fontFamily: F.display,
                fontWeight: 900,
                fontSize: 150,
                lineHeight: 1.08,
                letterSpacing: "-0.02em",
                color: col,
                textShadow: col !== C.text ? `0 0 40px ${col}99` : undefined,
                opacity: o,
                transform: `translateX(${(1 - s) * -60}px) scale(${1.5 - s * 0.5})`,
                transformOrigin: "0% 60%",
                filter: `blur(${Math.max(0, 1 - s) * 14}px)`,
              }}
            >
              {w}
            </div>
          );
        })}
      </div>

      <div style={{ position: "absolute", left: 92, right: 90, top: 860, ...blurIn(f, 48, 7, 10) }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 54, color: C.text, lineHeight: 1.1 }}>
          Sozinho. <span style={{ color: C.green }}>24 horas por dia</span>, no seu WhatsApp.
        </div>
        <div style={{ fontFamily: F.body, fontWeight: 500, fontStyle: "italic", fontSize: 36, color: C.muted, marginTop: 14 }}>
          Answers, books and sells on its own. 24/7.
        </div>
      </div>
    </AbsoluteFill>
  );
};
