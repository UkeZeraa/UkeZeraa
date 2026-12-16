import { AbsoluteFill, useCurrentFrame } from "remotion";
import { pop, tween } from "../../anim";
import { Icon } from "../../ui";
import { P, PF, shadow } from "../theme";
import { Eyebrow, fadeUp, MaskLine, Serif } from "../ui";

const CARDS = [
  { icon: "si-whatsapp.svg", t: "IA no WhatsApp", d: "Atende, agenda e qualifica leads." },
  { icon: "lu-sparkles.svg", t: "Automações", d: "n8n ligando as suas ferramentas." },
  { icon: "lu-layout-dashboard.svg", t: "Sistemas e painéis", d: "A operação inteira num lugar só." },
  { icon: "lu-globe.svg", t: "Sites que vendem", d: "Landing pages rápidas e objetivas." },
];

export const P4Services: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, top: 110 }}>
        <Eyebrow f={f} at={0}>O que eu entrego</Eyebrow>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 180, fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
        <MaskLine f={f} at={2}>Tecnologia que</MaskLine>
        <MaskLine f={f} at={8}>trabalha <Serif>sozinha.</Serif></MaskLine>
      </div>

      <div style={{ position: "absolute", left: 96, right: 96, top: 470, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
        {CARDS.map((c, i) => {
          const at = 16 + i * 5;
          const s = pop(f, at, 17, 0.8);
          return (
            <div
              key={c.t}
              style={{
                height: 330,
                padding: 34,
                borderRadius: 28,
                background: P.card,
                border: `1px solid ${P.line}`,
                boxShadow: shadow,
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                opacity: tween(f, at, at + 5, 0, 1),
                transform: `translateY(${(1 - s) * 70}px)`,
              }}
            >
              <div style={{ width: 76, height: 76, borderRadius: 20, background: P.greenSoft, display: "grid", placeItems: "center" }}>
                <Icon name={c.icon} size={40} color={P.green} />
              </div>
              <div>
                <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 42, letterSpacing: "-0.035em", color: P.ink, lineHeight: 1.05 }}>{c.t}</div>
                <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 29, color: P.ink2, lineHeight: 1.25, letterSpacing: "-0.01em" }}>{c.d}</div>
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 1210, fontFamily: PF.sans, fontWeight: 500, fontSize: 28, color: P.ink3, ...fadeUp(f, 50) }}>
        AI agents · automations · systems · websites
      </div>
    </AbsoluteFill>
  );
};
