import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, tween } from "../../anim";
import cues from "../cues.json";
import { P, PF } from "../theme";
import { fadeUp, ICONS, MaskLine, Serif, Stroke } from "../ui";

const K = cues.p1;
const LINES: [string, string[]][] = [
  ["Atende.", ICONS.chat],
  ["Agenda.", ICONS.calendar],
  ["Vende.", ICONS.trend],
];

/** Opens on the same full green frame the HyperFrames hook ends on. */
export const P1Title: React.FC = () => {
  const f = useCurrentFrame();
  const big = { fontFamily: PF.sans, fontWeight: 800, fontSize: 168, letterSpacing: "-0.055em", lineHeight: 0.98, color: "#fff" };
  const ring = tween(f, K.ring[0], K.ring[1], 0, 1, ease.inOut);
  const sweep = interpolate(f, [K.sweep, K.sweep + 16], [0, 1], { ...clamp, easing: ease.out });
  return (
    <AbsoluteFill style={{ background: P.green, overflow: "hidden" }}>
      {/* slow flat shapes give the world depth without glow */}
      <div style={{ position: "absolute", width: 1100, height: 1100, borderRadius: 9999, background: "#0c8247", left: 420 - f * 0.9, top: -520 + f * 0.5, opacity: tween(f, 2, 26, 0, 1) }} />
      <div style={{ position: "absolute", width: 760, height: 760, borderRadius: 9999, background: "#0a7a42", left: -380 + f * 0.6, top: 820 - f * 0.4, opacity: tween(f, 2, 26, 0, 1) }} />

      <div style={{ position: "absolute", left: 96, top: 120, ...fadeUp(f, K.eyebrow) }}>
        <span style={{ fontFamily: PF.sans, fontWeight: 600, fontSize: 28, letterSpacing: "0.14em", textTransform: "uppercase", color: P.greenText }}>
          Agente de IA · WhatsApp
        </span>
      </div>

      <div style={{ position: "absolute", left: 92, top: 250 }}>
        {LINES.map(([w, icon], i) => {
          const ip = tween(f, K.icons[i], K.icons[i] + 16, 0, 1, ease.out);
          return (
            <div key={w} style={{ position: "relative", height: 165 }}>
              <MaskLine f={f} at={K.lines[i]} style={big}>{w}</MaskLine>
              <div style={{ position: "absolute", left: 760, top: 26, width: 112, height: 112, borderRadius: 30, border: "2px solid rgba(255,255,255,0.35)", display: "grid", placeItems: "center", opacity: ip > 0 ? 1 : 0, transform: `scale(${0.7 + ip * 0.3}) rotate(${(1 - ip) * -12}deg)` }}>
                <Stroke paths={icon} p={ip} size={62} color="#fff" width={1.7} />
              </div>
            </div>
          );
        })}
      </div>

      {/* a thin line sweeps under the three verbs */}
      <div style={{ position: "absolute", left: 96, top: 770, width: 888, height: 2, background: "rgba(255,255,255,0.25)" }}>
        <div style={{ width: `${sweep * 100}%`, height: "100%", background: "#fff" }} />
      </div>

      <div style={{ position: "absolute", left: 96, right: 96, top: 850, display: "flex", alignItems: "center", gap: 34 }}>
        {/* 24 h clock: ring draws a full day, hand spins */}
        <div style={{ position: "relative", width: 150, height: 150, flex: "none", opacity: tween(f, K.ring[0] - 4, K.ring[0] + 2, 0, 1) }}>
          <svg width="150" height="150" viewBox="0 0 150 150">
            <circle cx="75" cy="75" r="66" stroke="rgba(255,255,255,0.25)" strokeWidth="6" fill="none" />
            <circle cx="75" cy="75" r="66" stroke="#fff" strokeWidth="6" fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ring} strokeLinecap="round" transform="rotate(-90 75 75)" />
            <line x1="75" y1="75" x2="75" y2="30" stroke="#fff" strokeWidth="6" strokeLinecap="round" transform={`rotate(${ring * 360} 75 75)`} />
            <circle cx="75" cy="75" r="7" fill="#fff" />
          </svg>
        </div>
        <div>
          <MaskLine f={f} at={K.sub} style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 58, letterSpacing: "-0.03em", color: "#fff", lineHeight: 1.05 }}>
            <Serif color="#fff" size={80}>Sozinho,</Serif>
          </MaskLine>
          <MaskLine f={f} at={K.sub + 5} style={{ fontFamily: PF.sans, fontWeight: 600, fontSize: 54, letterSpacing: "-0.035em", color: "#fff" }}>
            24 horas por dia.
          </MaskLine>
          <div style={{ marginTop: 14, fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: P.greenText, ...fadeUp(f, K.sub + 14) }}>Answers, books and sells on its own. 24/7.</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
