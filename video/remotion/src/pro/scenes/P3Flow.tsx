import { AbsoluteFill, useCurrentFrame } from "remotion";
import { tween } from "../../anim";
import { P, PF } from "../theme";
import { Eyebrow, fadeUp, MaskLine, Serif } from "../ui";

const STEPS = [
  { n: "01", t: "O cliente chama no WhatsApp", s: "A qualquer hora · any time" },
  { n: "02", t: "A IA entende o pedido", s: "OpenAI ou Claude · natural language" },
  { n: "03", t: "Consulta a agenda e fecha", s: "Oferece horários e confirma · books it" },
  { n: "04", t: "Lembrete e follow-up", s: "Menos faltas · fewer no-shows" },
];

export const P3Flow: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, top: 110 }}>
        <Eyebrow f={f} at={0}>Como funciona</Eyebrow>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 180, fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
        <MaskLine f={f} at={2}>Quatro passos.</MaskLine>
        <MaskLine f={f} at={8}><Serif>Zero espera.</Serif></MaskLine>
      </div>

      <div style={{ position: "absolute", left: 96, right: 96, top: 430 }}>
        {STEPS.map((s, i) => {
          const at = 18 + i * 18;
          const lineW = tween(f, at - 4, at + 16, 0, 1);
          return (
            <div key={s.n} style={{ position: "relative", height: 150 }}>
              <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 2, background: P.line }}>
                <div style={{ width: `${lineW * 100}%`, height: "100%", background: P.ink }} />
              </div>
              <div style={{ position: "absolute", left: 0, top: 30, fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: P.green, fontVariantNumeric: "tabular-nums", ...fadeUp(f, at, 16) }}>{s.n}</div>
              <div style={{ position: "absolute", left: 110, right: 0, top: 24 }}>
                <MaskLine f={f} at={at} style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 46, letterSpacing: "-0.03em", color: P.ink }}>{s.t}</MaskLine>
                <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: P.ink3, letterSpacing: "-0.01em", ...fadeUp(f, at + 5, 12) }}>{s.s}</div>
              </div>
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: "absolute",
          left: 96,
          right: 96,
          top: 1060,
          padding: "30px 34px",
          borderRadius: 24,
          background: P.ink,
          color: "#fff",
          ...fadeUp(f, 112, 40, 16),
        }}
      >
        <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 40, letterSpacing: "-0.03em", lineHeight: 1.15 }}>
          Caso difícil? O agente <Serif color="#7fd6a4">passa para um humano.</Serif>
        </div>
        <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 28, color: "#a9a8ae" }}>É isso que gera confiança · that's what builds trust.</div>
      </div>
    </AbsoluteFill>
  );
};
