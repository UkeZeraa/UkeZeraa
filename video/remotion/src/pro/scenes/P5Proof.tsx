import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../../anim";
import cues from "../cues.json";
import { P, PF } from "../theme";
import { fadeUp, ICONS, MaskLine, Serif, Stroke } from "../ui";

const K = cues.p5;
const STACK = ["n8n", "OpenAI", "Claude", "WhatsApp API", "Node.js", "Supabase", "Next.js", "Postgres"];
const TICK_POS = [0.06, 0.18, 0.31, 0.47, 0.62, 0.78, 0.93]; // where along the day each answered message lands

export const P5Proof: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(tween(f, K.count[0], K.count[1], 0, 24, ease.out));
  const slash = pop(f, K.slash, 12, 0.6);
  const dot = interpolate(f, K.dot, [0, 1], { ...clamp, easing: ease.inOut });
  const marquee = -(f * 2.4) % 1080;
  const W = 888;
  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, right: 96, top: 140 }}>
        <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 280, letterSpacing: "-0.07em", lineHeight: 0.9, color: P.ink, fontVariantNumeric: "tabular-nums" }}>
          {String(n).padStart(2, "0")}
          <span style={{ display: "inline-block", color: P.green, opacity: tween(f, K.slash, K.slash + 3, 0, 1), transform: `translateY(${(1 - slash) * 40}px)` }}>/7</span>
        </div>
        <div style={{ marginTop: 26, height: 2, background: P.ink, width: `${tween(f, K.line[0], K.line[1], 0, 100)}%` }} />
        <div style={{ marginTop: 36, fontFamily: PF.sans, fontWeight: 700, fontSize: 62, letterSpacing: "-0.045em", lineHeight: 1.05, color: P.ink }}>
          <MaskLine f={f} at={K.text[0]}>Nenhuma mensagem</MaskLine>
          <MaskLine f={f} at={K.text[1]}><Serif>sem resposta.</Serif></MaskLine>
        </div>
      </div>

      {/* a whole day passes: every message along the way gets answered */}
      <div style={{ position: "absolute", left: 96, width: W, top: 900, ...fadeUp(f, K.dot[0] - 8, 20, 10) }}>
        <div style={{ position: "relative", height: 70 }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 34, height: 2, background: P.line }} />
          <div style={{ position: "absolute", left: 0, width: dot * W, top: 34, height: 2, background: P.green }} />
          {TICK_POS.map((x, i) => {
            const s = pop(f, K.ticks[i], 12, 0.6);
            return (
              <div key={i} style={{ position: "absolute", left: x * W - 20, top: 15, width: 40, height: 40, borderRadius: 99, background: P.green, display: "grid", placeItems: "center", transform: `scale(${s})` }}>
                <Stroke paths={ICONS.check} p={tween(f, K.ticks[i] + 2, K.ticks[i] + 9, 0, 1)} size={24} color="#fff" width={3} />
              </div>
            );
          })}
          <div style={{ position: "absolute", left: dot * W - 12, top: 23, width: 24, height: 24, borderRadius: 99, background: P.ink, border: "4px solid #fff" }} />
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: PF.sans, fontWeight: 600, fontSize: 26, color: P.ink3, fontVariantNumeric: "tabular-nums" }}>
          {["00h", "06h", "12h", "18h", "24h"].map((h) => <span key={h}>{h}</span>)}
        </div>
      </div>

      {/* stack marquee */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1110, overflow: "hidden", ...fadeUp(f, 46, 16, 12) }}>
        <div style={{ display: "flex", gap: 14, transform: `translateX(${marquee}px)`, width: 3000 }}>
          {[...STACK, ...STACK, ...STACK].map((s, i) => (
            <div key={i} style={{ flex: "none", padding: "14px 26px", borderRadius: 999, border: `1px solid ${P.line}`, background: P.card, fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: P.ink2 }}>{s}</div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
