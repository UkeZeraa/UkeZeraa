import { AbsoluteFill, useCurrentFrame } from "remotion";
import { P, PF } from "../theme";
import { fadeUp, MaskLine, Serif } from "../ui";

/** Opens on the same full green frame the HyperFrames hook ends on. */
export const P1Title: React.FC = () => {
  const f = useCurrentFrame();
  const big = { fontFamily: PF.sans, fontWeight: 800, fontSize: 168, letterSpacing: "-0.055em", lineHeight: 0.98, color: "#fff" };
  return (
    <AbsoluteFill style={{ background: P.green }}>
      <div style={{ position: "absolute", left: 96, top: 120, ...fadeUp(f, 4) }}>
        <span style={{ fontFamily: PF.sans, fontWeight: 600, fontSize: 28, letterSpacing: "0.14em", textTransform: "uppercase", color: P.greenText }}>
          Agente de IA · WhatsApp
        </span>
      </div>
      <div style={{ position: "absolute", left: 92, top: 250 }}>
        <MaskLine f={f} at={6} style={big}>Atende.</MaskLine>
        <MaskLine f={f} at={14} style={big}>Agenda.</MaskLine>
        <MaskLine f={f} at={22} style={big}>Vende.</MaskLine>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 860 }}>
        <MaskLine f={f} at={38} style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 60, letterSpacing: "-0.03em", color: "#fff" }}>
          <Serif color="#fff" size={84}>Sozinho,</Serif> 24 horas por dia.
        </MaskLine>
        <div style={{ marginTop: 22, fontFamily: PF.sans, fontWeight: 500, fontSize: 32, color: P.greenText, letterSpacing: "-0.01em", ...fadeUp(f, 50) }}>
          Answers, books and sells on its own. 24/7.
        </div>
      </div>
    </AbsoluteFill>
  );
};
