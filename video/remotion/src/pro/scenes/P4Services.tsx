import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../../anim";
import cues from "../cues.json";
import { P, PF, shadow } from "../theme";
import { Eyebrow, fadeUp, MaskLine, Ripple, Serif } from "../ui";

const K = cues.p4;

/** Mini live illustrations, one per service */
const WaMini: React.FC<{ f: number }> = ({ f }) => (
  <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
    <div style={{ alignSelf: "flex-start", width: 150, height: 34, borderRadius: "4px 14px 14px 14px", background: "#efede8" }} />
    <div style={{ alignSelf: "flex-end", padding: "12px 16px", borderRadius: "14px 4px 14px 14px", background: P.greenSoft, display: "flex", gap: 7 }}>
      {[0, 1, 2].map((i) => {
        const y = Math.max(0, Math.sin((f / 30) * Math.PI * 4 - i * 0.9));
        return <div key={i} style={{ width: 10, height: 10, borderRadius: 99, background: P.green, opacity: 0.4 + 0.6 * y, transform: `translateY(${-y * 5}px)` }} />;
      })}
    </div>
  </div>
);

const FlowMini: React.FC<{ f: number }> = ({ f }) => {
  const nodes = [24, 140, 256];
  const t = ((Math.max(0, f - K.flowPulse) % 36) / 36) * 2; // 0..2 along two edges
  const px = t < 1 ? nodes[0] + (nodes[1] - nodes[0]) * t : nodes[1] + (nodes[2] - nodes[1]) * (t - 1);
  const active = Math.floor(t + 0.15);
  return (
    <svg width="290" height="90" viewBox="0 0 290 90">
      <line x1={nodes[0]} y1="45" x2={nodes[2]} y2="45" stroke={P.line} strokeWidth="4" />
      {nodes.map((x, i) => (
        <rect key={x} x={x - 22} y="23" width="44" height="44" rx="12" fill={f >= K.flowPulse && i <= active ? P.green : "#fff"} stroke={P.green} strokeWidth="3" />
      ))}
      {f >= K.flowPulse ? <circle cx={px} cy="45" r="7" fill={P.ink} /> : null}
    </svg>
  );
};

const BarsMini: React.FC<{ f: number }> = ({ f }) => {
  const hs = [0.45, 0.7, 0.55, 0.9, 0.75];
  return (
    <div style={{ display: "flex", alignItems: "flex-end", gap: 12, height: 90 }}>
      {hs.map((h, i) => {
        const g = tween(f, K.bars + i * 3, K.bars + i * 3 + 14, 0, 1, ease.out);
        const live = 1 + Math.sin(f / 9 + i) * 0.06 * g;
        return <div key={i} style={{ width: 32, height: 90 * h * g * live, borderRadius: 8, background: i === 3 ? P.green : "#d9d6cf" }} />;
      })}
    </div>
  );
};

const SiteMini: React.FC<{ f: number }> = ({ f }) => {
  const press = interpolate(f, [K.siteClick - 2, K.siteClick, K.siteClick + 5], [0, 1, 0], clamp);
  const load = tween(f, 36, 60, 0, 1);
  return (
    <div style={{ width: 290, height: 96, borderRadius: 12, border: `1px solid ${P.line}`, overflow: "hidden", position: "relative" }}>
      <div style={{ height: 18, background: "#efede8", display: "flex", gap: 5, alignItems: "center", padding: "0 8px" }}>
        {[0, 1, 2].map((i) => <div key={i} style={{ width: 7, height: 7, borderRadius: 9, background: "#cfccc4" }} />)}
      </div>
      <div style={{ padding: "10px 12px", display: "flex", flexDirection: "column", gap: 7 }}>
        <div style={{ height: 9, width: `${70 * load}%`, borderRadius: 5, background: "#d9d6cf" }} />
        <div style={{ height: 9, width: `${45 * load}%`, borderRadius: 5, background: "#e6e3dc" }} />
      </div>
      <div style={{ position: "absolute", right: 12, bottom: 10, padding: "6px 14px", borderRadius: 999, background: P.green, color: "#fff", fontFamily: PF.sans, fontWeight: 700, fontSize: 16, transform: `scale(${1 - press * 0.12})`, opacity: load }}>
        Comprar
        <Ripple x={36} y={14} t={f - K.siteClick} size={70} />
      </div>
    </div>
  );
};

const CARDS = [
  { Mini: WaMini, t: "IA no WhatsApp", d: "Atende, agenda e qualifica leads." },
  { Mini: FlowMini, t: "Automações", d: "n8n ligando as suas ferramentas." },
  { Mini: BarsMini, t: "Sistemas e painéis", d: "A operação inteira num lugar só." },
  { Mini: SiteMini, t: "Sites que vendem", d: "Landing pages rápidas e objetivas." },
];

export const P4Services: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, top: 110 }}>
        <Eyebrow f={f} at={0}>O que eu entrego</Eyebrow>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 180, fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
        <MaskLine f={f} at={K.title[0]}>Tecnologia que</MaskLine>
        <MaskLine f={f} at={K.title[1]}>trabalha <Serif>sozinha.</Serif></MaskLine>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 450, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
        {CARDS.map(({ Mini, t, d }, i) => {
          const at = K.cards[i];
          const s = pop(f, at, 17, 0.8);
          return (
            <div key={t} style={{ height: 360, padding: 30, borderRadius: 28, background: P.card, border: `1px solid ${P.line}`, boxShadow: shadow, display: "flex", flexDirection: "column", justifyContent: "space-between", opacity: tween(f, at, at + 5, 0, 1), transform: `translateY(${(1 - s) * 80}px) rotate(${(1 - s) * (i % 2 ? 3 : -3)}deg)` }}>
              <div style={{ height: 110, display: "flex", alignItems: "center" }}>
                <Mini f={f} />
              </div>
              <div>
                <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 42, letterSpacing: "-0.035em", color: P.ink, lineHeight: 1.05 }}>{t}</div>
                <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 29, color: P.ink2, lineHeight: 1.25, letterSpacing: "-0.01em" }}>{d}</div>
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 1240, fontFamily: PF.sans, fontWeight: 500, fontSize: 28, color: P.ink3, ...fadeUp(f, 50) }}>
        AI agents · automations · systems · websites
      </div>
    </AbsoluteFill>
  );
};
