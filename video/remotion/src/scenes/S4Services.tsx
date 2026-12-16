import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { blurIn, clamp, ease, pop, tween } from "../anim";
import { C, F } from "../theme";
import { Icon, Kicker, Words } from "../ui";

const CARDS = [
  { icon: "si-whatsapp.svg", t: "IA no WhatsApp", d: "Atende, agenda e qualifica leads", col: C.green },
  { icon: "lu-sparkles.svg", t: "Automações", d: "n8n ligando todas as suas ferramentas", col: C.cyan },
  { icon: "lu-layout-dashboard.svg", t: "Sistemas e painéis", d: "Sua operação inteira num lugar só", col: C.violetText },
  { icon: "lu-globe.svg", t: "Sites que vendem", d: "Landing pages rápidas e no ponto", col: C.magenta },
];

export const S4Services: React.FC = () => {
  const f = useCurrentFrame();
  const sweep = interpolate(f, [70, 110], [-0.4, 1.4], { ...clamp, easing: ease.inOut });
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 90, top: 120 }}>
        <Kicker f={f} at={0} color={C.magenta}>O QUE EU CONSTRUO</Kicker>
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, top: 205 }}>
        <Words f={f} at={2} size={72} words={[["Tecnologia"], ["que"], ["\n"], ["trabalha", C.magenta], ["sozinha.", C.magenta]]} />
      </div>

      <div style={{ position: "absolute", left: 90, right: 90, top: 560, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 26, perspective: 1400 }}>
        {CARDS.map((c, i) => {
          const at = 16 + i * 6;
          const s = pop(f, at, 13, 0.7);
          const rot = (1 - s) * 95;
          const highlight = Math.max(0, 1 - Math.abs(sweep - (i % 2) * 0.35 - Math.floor(i / 2) * 0.35) * 3);
          return (
            <div
              key={c.t}
              style={{
                height: 300,
                borderRadius: 28,
                padding: 32,
                background: "linear-gradient(160deg, rgba(36,22,64,0.95), rgba(18,10,36,0.95))",
                border: `1px solid ${highlight > 0.1 ? c.col : C.hairStrong}`,
                boxShadow: `0 30px 70px rgba(0,0,0,0.5), 0 0 ${50 * highlight}px ${c.col}66`,
                transform: `rotateY(${i % 2 === 0 ? -rot : rot}deg) translateY(${(1 - s) * 60}px)`,
                transformOrigin: i % 2 === 0 ? "0% 50%" : "100% 50%",
                opacity: tween(f, at, at + 4, 0, 1),
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
              }}
            >
              <div style={{ width: 84, height: 84, borderRadius: 22, background: `${c.col}1c`, border: `1px solid ${c.col}66`, display: "grid", placeItems: "center" }}>
                <Icon name={c.icon} size={46} color={c.col} />
              </div>
              <div>
                <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 44, color: C.text, lineHeight: 1.02 }}>{c.t}</div>
                <div style={{ fontFamily: F.body, fontWeight: 500, fontSize: 30, color: C.soft, lineHeight: 1.15, marginTop: 8 }}>{c.d}</div>
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, top: 1240, textAlign: "center", fontFamily: F.body, fontStyle: "italic", fontWeight: 500, fontSize: 32, color: C.muted, ...blurIn(f, 50) }}>
        AI agents · automations · systems · websites
      </div>
    </AbsoluteFill>
  );
};
