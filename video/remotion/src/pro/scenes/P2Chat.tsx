import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../../anim";
import { Icon } from "../../ui";
import { P, PF } from "../theme";
import { fadeUp, MaskLine, Serif } from "../ui";

type Msg = { at: number; me: boolean; text: string; time: string };
const MSGS: Msg[] = [
  { at: 8, me: false, text: "Oi! Tem horário amanhã?", time: "23:47" },
  { at: 52, me: true, text: "Tenho sim! 10h, 14h ou 16h30. Qual fica melhor pra você?", time: "23:47" },
  { at: 92, me: false, text: "14h, por favor", time: "23:48" },
  { at: 128, me: true, text: "Fechado! Amanhã às 14h. Te lembro 1h antes.", time: "23:48" },
];
const TYPING: [number, number][] = [
  [24, 52],
  [104, 128],
];

const Bubble: React.FC<{ m: Msg; f: number }> = ({ m, f }) => {
  const s = pop(f, m.at, 16, 0.7);
  return (
    <div style={{ display: "flex", justifyContent: m.me ? "flex-end" : "flex-start", opacity: tween(f, m.at, m.at + 4, 0, 1), transform: `translateY(${(1 - s) * 30}px) scale(${0.94 + s * 0.06})`, transformOrigin: m.me ? "100% 100%" : "0% 100%" }}>
      <div
        style={{
          maxWidth: 470,
          padding: "14px 18px 8px",
          borderRadius: m.me ? "20px 4px 20px 20px" : "4px 20px 20px 20px",
          background: m.me ? P.waOut : "#fff",
          boxShadow: "0 1px 1px rgba(0,0,0,0.08)",
        }}
      >
        <div style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 31, lineHeight: 1.25, color: P.ink, letterSpacing: "-0.01em" }}>{m.text}</div>
        <div style={{ textAlign: "right", fontFamily: PF.sans, fontSize: 20, color: "#667781", marginTop: 4 }}>
          {m.time} {m.me ? <span style={{ color: P.tick, fontWeight: 700 }}>✓✓</span> : null}
        </div>
      </div>
    </div>
  );
};

const Typing: React.FC<{ f: number; from: number }> = ({ f, from }) => (
  <div style={{ display: "flex", justifyContent: "flex-end" }}>
    <div style={{ padding: "20px 22px", borderRadius: "20px 4px 20px 20px", background: P.waOut, display: "flex", gap: 8 }}>
      {[0, 1, 2].map((i) => {
        const y = Math.max(0, Math.sin(((f - from) / 30) * Math.PI * 4 - i * 0.9));
        return <div key={i} style={{ width: 12, height: 12, borderRadius: 99, background: "#667781", opacity: 0.45 + 0.55 * y, transform: `translateY(${-y * 6}px)` }} />;
      })}
    </div>
  </div>
);

export const P2Chat: React.FC = () => {
  const f = useCurrentFrame();
  const swap = 150;
  const scroll = interpolate(f, [120, 136], [0, -120], { ...clamp, easing: ease.inOut });
  // camera: slow push across the scene, quick punch-in on the booking
  const push = interpolate(f, [0, 225], [1, 1.04], clamp);
  const punch = interpolate(f, [140, 152, 200, 215], [0, 1, 1, 0.6], { ...clamp, easing: ease.inOut });
  const camScale = push * (1 + punch * 0.08);
  const phone = pop(f, 0, 18, 0.9);
  const card = pop(f, 168, 15, 0.8);

  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 96, right: 96, top: 110, height: 220 }}>
        <div style={{ position: "absolute", fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
          <MaskLine f={f} at={2} out={swap}>Respondeu</MaskLine>
          <MaskLine f={f} at={8} out={swap + 3}><Serif>na hora.</Serif></MaskLine>
        </div>
        <div style={{ position: "absolute", fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
          <MaskLine f={f} at={swap + 8}>Agendou</MaskLine>
          <MaskLine f={f} at={swap + 13}><Serif>sozinho.</Serif></MaskLine>
        </div>
      </div>

      <AbsoluteFill style={{ transform: `scale(${camScale})`, transformOrigin: "60% 70%" }}>
        {/* phone, bleeding off the bottom edge */}
        <div
          style={{
            position: "absolute",
            left: 290,
            top: 380 + (1 - phone) * 160,
            width: 620,
            height: 1150,
            borderRadius: 78,
            background: "#1b1b1d",
            padding: 16,
            boxShadow: "0 50px 100px rgba(17,17,19,0.25), 0 10px 30px rgba(17,17,19,0.12)",
            opacity: tween(f, 0, 6, 0, 1),
          }}
        >
          <div style={{ width: "100%", height: "100%", borderRadius: 64, overflow: "hidden", background: P.waWall, position: "relative" }}>
            <div style={{ position: "relative", zIndex: 2, height: 150, background: P.green, display: "flex", alignItems: "flex-end", gap: 18, padding: "0 28px 22px" }}>
              <div style={{ width: 66, height: 66, borderRadius: 99, background: "#fff", display: "grid", placeItems: "center" }}>
                <Icon name="lu-bot.svg" size={36} color={P.green} />
              </div>
              <div>
                <div style={{ fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: "#fff", letterSpacing: "-0.01em" }}>Assistente · Sua Empresa</div>
                <div style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 22, color: P.greenText }}>online</div>
              </div>
            </div>
            <div style={{ position: "absolute", left: 22, right: 22, top: 180, display: "flex", flexDirection: "column", gap: 16, transform: `translateY(${scroll}px)` }}>
              <Bubble m={MSGS[0]} f={f} />
              {f >= TYPING[0][0] && f < TYPING[0][1] ? <Typing f={f} from={TYPING[0][0]} /> : <Bubble m={MSGS[1]} f={f} />}
              <Bubble m={MSGS[2]} f={f} />
              {f >= TYPING[1][0] && f < TYPING[1][1] ? <Typing f={f} from={TYPING[1][0]} /> : <Bubble m={MSGS[3]} f={f} />}
            </div>
          </div>
        </div>

        {/* calendar card that the agent created */}
        <div
          style={{
            position: "absolute",
            left: 96,
            top: 1000,
            width: 430,
            padding: "26px 28px",
            borderRadius: 26,
            background: P.card,
            border: `1px solid ${P.line}`,
            boxShadow: "0 30px 60px rgba(17,17,19,0.14)",
            opacity: tween(f, 168, 172, 0, 1),
            transform: `translateX(${(1 - card) * -80}px) rotate(${(1 - card) * -4}deg)`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: PF.sans, fontWeight: 600, fontSize: 24, letterSpacing: "0.1em", textTransform: "uppercase", color: P.green }}>
            <Icon name="lu-calendar-days.svg" size={28} color={P.green} /> Agenda
          </div>
          <div style={{ marginTop: 14, fontFamily: PF.sans, fontWeight: 700, fontSize: 36, letterSpacing: "-0.03em", color: P.ink }}>Qui, 14:00</div>
          <div style={{ marginTop: 4, fontFamily: PF.sans, fontWeight: 500, fontSize: 28, color: P.ink2 }}>Novo cliente · confirmado</div>
          <div style={{ marginTop: 16, height: 6, borderRadius: 6, background: P.greenSoft, overflow: "hidden" }}>
            <div style={{ width: `${tween(f, 176, 200, 0, 100)}%`, height: "100%", background: P.green }} />
          </div>
          <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 24, color: P.ink3, ...fadeUp(f, 196, 8, 8) }}>Lembrete agendado · 13:00</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
