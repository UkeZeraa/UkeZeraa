import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, pop, tween } from "../../anim";
import { Icon } from "../../ui";
import { P, PF } from "../theme";
import { fadeUp, MaskLine, Serif } from "../ui";

export const P6CTA: React.FC = () => {
  const f = useCurrentFrame();
  const btn = pop(f, 44, 16, 0.8);
  const shine = interpolate(f, [62, 86], [-30, 130], clamp);
  return (
    <AbsoluteFill style={{ background: P.ink }}>
      <div style={{ position: "absolute", left: 96, right: 96, top: 150, fontFamily: PF.sans, fontWeight: 800, fontSize: 96, letterSpacing: "-0.05em", lineHeight: 1, color: "#fff" }}>
        <MaskLine f={f} at={4}>Quer isso no</MaskLine>
        <MaskLine f={f} at={10}>seu <Serif color="#7fd6a4">negócio?</Serif></MaskLine>
      </div>

      <div style={{ position: "absolute", left: 96, right: 96, top: 560 }}>
        <div style={{ height: 1, background: "#2c2c31" }}>
          <div style={{ width: `${tween(f, 16, 40, 0, 100)}%`, height: "100%", background: "#fff" }} />
        </div>
        <div style={{ marginTop: 44, fontFamily: PF.sans, fontWeight: 700, fontSize: 64, letterSpacing: "-0.04em", color: "#fff", ...fadeUp(f, 22) }}>Kaique Pires</div>
        <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 34, color: "#a9a8ae", letterSpacing: "-0.01em", ...fadeUp(f, 28) }}>
          IA e automação para negócios · Ascend Digital
        </div>
      </div>

      <div
        style={{
          position: "absolute",
          left: 96,
          right: 96,
          top: 880,
          height: 130,
          borderRadius: 999,
          background: "#fff",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 20,
          overflow: "hidden",
          opacity: tween(f, 44, 48, 0, 1),
          transform: `translateY(${(1 - btn) * 40}px) scale(${0.96 + btn * 0.04})`,
        }}
      >
        <Icon name="si-whatsapp.svg" size={50} color={P.green} />
        <span style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 44, letterSpacing: "-0.03em", color: P.ink }}>Comente “IA” e eu te mostro</span>
        <div style={{ position: "absolute", top: -40, bottom: -40, width: 140, left: `${shine}%`, background: "linear-gradient(90deg, rgba(17,17,19,0), rgba(17,17,19,0.06), rgba(17,17,19,0))", transform: "skewX(-20deg)" }} />
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 1050, textAlign: "center", fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: "#77767d", ...fadeUp(f, 56) }}>
        Comment “AI” and I’ll show you how it works.
      </div>
    </AbsoluteFill>
  );
};
