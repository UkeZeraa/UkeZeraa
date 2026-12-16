import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../../anim";
import cues from "../cues.json";
import { P, PF } from "../theme";
import { Eyebrow, fadeUp, ICONS, MaskLine, Serif, Stroke } from "../ui";

const K = cues.p3;
const STEPS = [
  { icon: ICONS.chat, t: "O cliente chama no WhatsApp", s: "A qualquer hora · any time" },
  { icon: ICONS.spark, t: "A IA entende o pedido", s: "" },
  { icon: ICONS.calendar, t: "Consulta a agenda e fecha", s: "Oferece horários e confirma · books it" },
  { icon: ICONS.bell, t: "Lembrete e follow-up", s: "Menos faltas · fewer no-shows" },
];
const TOP = 430;
const ROW = 150;
const CX = 96 + 40; // icon column centre

export const P3Flow: React.FC = () => {
  const f = useCurrentFrame();
  const packet = interpolate(f, K.packet, [0, 3], { ...clamp, easing: ease.inOut });
  const toggle = tween(f, K.toggle, K.toggle + 10, 0, 1, ease.inOut);
  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, top: 110 }}>
        <Eyebrow f={f} at={0}>Como funciona</Eyebrow>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 180, fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
        <MaskLine f={f} at={K.title[0]}>Quatro passos.</MaskLine>
        <MaskLine f={f} at={K.title[1]}><Serif>Zero espera.</Serif></MaskLine>
      </div>

      {/* rail + travelling packet */}
      <div style={{ position: "absolute", left: CX - 1, top: TOP + 40, width: 2, height: ROW * 3, background: P.line }} />
      <div style={{ position: "absolute", left: CX - 1, top: TOP + 40, width: 2, height: ROW * 3 * (packet / 3), background: P.green }} />
      <div style={{ position: "absolute", left: CX - 9, top: TOP + 40 + packet * ROW - 9, width: 18, height: 18, borderRadius: 99, background: P.green, border: "4px solid #fff", boxShadow: "0 2px 8px rgba(17,17,19,0.2)", opacity: interpolate(f, [K.packet[0], K.packet[0] + 3, K.packet[1], K.packet[1] + 6], [0, 1, 1, 0], clamp) }} />

      {STEPS.map((s, i) => {
        const at = K.rows[i];
        const lit = pop(f, at, 12, 0.6);
        const on = f >= at;
        return (
          <div key={s.t} style={{ position: "absolute", left: 96, right: 96, top: TOP + i * ROW, height: ROW }}>
            <div style={{ position: "absolute", left: 0, top: 0, width: 80, height: 80, borderRadius: 22, background: on ? P.green : P.card, border: `1px solid ${on ? P.green : P.line}`, display: "grid", placeItems: "center", transform: `scale(${0.85 + lit * 0.15})`, opacity: tween(f, at - 10, at - 4, 0, 1) }}>
              <Stroke paths={s.icon} p={tween(f, at, at + 14, 0, 1)} size={42} color={on ? "#fff" : P.ink3} width={1.9} />
            </div>
            <div style={{ position: "absolute", left: 112, right: 0, top: 4 }}>
              <MaskLine f={f} at={at} style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 46, letterSpacing: "-0.03em", color: P.ink }}>{s.t}</MaskLine>
              {i === 1 ? (
                <div style={{ marginTop: 12, display: "flex", gap: 10 }}>
                  {["OpenAI", "Claude", "linguagem natural"].map((c, k) => (
                    <span key={c} style={{ padding: "6px 16px", borderRadius: 999, background: k < 2 ? P.greenSoft : "transparent", border: k < 2 ? "none" : `1px solid ${P.line}`, fontFamily: PF.sans, fontWeight: 600, fontSize: 26, color: k < 2 ? P.green : P.ink3, ...fadeUp(f, (K.chips[k] ?? K.chips[1] + 4), 12, 8) }}>
                      {c}
                    </span>
                  ))}
                </div>
              ) : (
                <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: P.ink3, letterSpacing: "-0.01em", ...fadeUp(f, at + 5, 12) }}>{s.s}</div>
              )}
            </div>
          </div>
        );
      })}

      {/* hand-off: the agent flips the conversation to a person */}
      <div style={{ position: "absolute", left: 96, right: 96, top: 1050, padding: "28px 32px", borderRadius: 26, background: P.ink, color: "#fff", display: "flex", alignItems: "center", gap: 28, ...fadeUp(f, K.handoff, 50, 16) }}>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 38, letterSpacing: "-0.03em", lineHeight: 1.15 }}>
            Caso difícil? <Serif color="#7fd6a4">Passa para um humano.</Serif>
          </div>
          <div style={{ marginTop: 8, fontFamily: PF.sans, fontWeight: 500, fontSize: 27, color: "#a9a8ae" }}>É isso que gera confiança · builds trust.</div>
        </div>
        <div style={{ flex: "none", textAlign: "center" }}>
          <div style={{ position: "relative", width: 132, height: 70, borderRadius: 999, background: toggle > 0.5 ? "#fff" : P.green }}>
            <div style={{ position: "absolute", top: 7, left: 7 + toggle * 62, width: 56, height: 56, borderRadius: 99, background: toggle > 0.5 ? P.ink : "#fff", display: "grid", placeItems: "center" }}>
              <Stroke paths={toggle > 0.5 ? ICONS.user : ICONS.spark} p={1} size={30} color={toggle > 0.5 ? "#fff" : P.green} width={2.2} />
            </div>
          </div>
          <div style={{ marginTop: 8, fontFamily: PF.sans, fontWeight: 600, fontSize: 24, color: "#a9a8ae" }}>{toggle > 0.5 ? "Humano" : "IA"}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
