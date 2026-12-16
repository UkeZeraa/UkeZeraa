import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { blurIn, clamp, ease, pop, tween } from "../anim";
import { C, F } from "../theme";
import { Icon, Kicker } from "../ui";

type Msg = { at: number; me: boolean; text: string; time: string; h: number };
const MSGS: Msg[] = [
  { at: 8, me: false, text: "Oi! Tem horário amanhã?", time: "23:47", h: 120 },
  { at: 52, me: true, text: "Tenho sim! 10h, 14h ou 16h30. Qual fica melhor pra você?", time: "23:47", h: 170 },
  { at: 92, me: false, text: "14h, por favor", time: "23:48", h: 120 },
  { at: 128, me: true, text: "Fechado! Amanhã às 14h. Te lembro 1h antes.", time: "23:48", h: 210 },
];
const TYPING = [
  [24, 52],
  [104, 128],
];

const Bubble: React.FC<{ m: Msg; f: number }> = ({ m, f }) => {
  const s = pop(f, m.at, 13, 0.6);
  const o = tween(f, m.at, m.at + 4, 0, 1);
  return (
    <div style={{ display: "flex", justifyContent: m.me ? "flex-end" : "flex-start", opacity: o, transform: `scale(${0.7 + s * 0.3})`, transformOrigin: m.me ? "100% 100%" : "0% 100%" }}>
      <div
        style={{
          maxWidth: 620,
          padding: "18px 24px 12px",
          borderRadius: m.me ? "26px 26px 8px 26px" : "26px 26px 26px 8px",
          background: m.me ? "linear-gradient(135deg, #0f3d2a, #0c2f24)" : "#241640",
          border: `1px solid ${m.me ? "#1f7a4d" : "#33235c"}`,
        }}
      >
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 40, lineHeight: 1.14, color: C.text }}>{m.text}</div>
        {m.me && m.at === 128 ? (
          <div style={{ marginTop: 12, display: "inline-flex", alignItems: "center", gap: 10, padding: "8px 14px", borderRadius: 12, background: `${C.green}1f`, border: `1px solid ${C.green}66`, ...blurIn(f, 142, 6, 6) }}>
            <Icon name="lu-calendar-days.svg" size={28} color={C.green} />
            <span style={{ fontFamily: F.mono, fontSize: 26, color: C.green }}>AGENDADO · QUI 14:00</span>
          </div>
        ) : null}
        <div style={{ textAlign: "right", fontFamily: F.mono, fontSize: 24, color: C.muted, marginTop: 6 }}>
          {m.time} {m.me ? <span style={{ color: C.cyan }}>✓✓</span> : null}
        </div>
      </div>
    </div>
  );
};

const Typing: React.FC<{ f: number; from: number; to: number }> = ({ f, from, to }) => {
  if (f < from || f >= to) return null;
  const o = interpolate(f, [from, from + 4, to - 3, to], [0, 1, 1, 0], clamp);
  return (
    <div style={{ display: "flex", justifyContent: "flex-end", opacity: o }}>
      <div style={{ padding: "22px 26px", borderRadius: "26px 26px 8px 26px", background: "#0f3d2a", border: "1px solid #1f7a4d", display: "flex", gap: 10 }}>
        {[0, 1, 2].map((i) => {
          const y = Math.sin(((f - from) / 30) * Math.PI * 4 - i * 0.9);
          return <div key={i} style={{ width: 14, height: 14, borderRadius: 99, background: C.green, opacity: 0.5 + 0.5 * Math.max(0, y), transform: `translateY(${-Math.max(0, y) * 8}px)` }} />;
        })}
      </div>
    </div>
  );
};

export const S2Chat: React.FC = () => {
  const f = useCurrentFrame();
  // feed scroll as messages stack up
  const scroll = interpolate(f, [86, 100, 122, 136], [0, -40, -40, -150], { ...clamp, easing: ease.inOut });
  const titleSwap = f >= 150;
  const toast = pop(f, 168, 14, 0.7);
  const phoneIn = pop(f, 0, 16, 0.8);

  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 90, right: 90, top: 110, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <Kicker f={f} at={0} color={C.cyan}>DEMO AO VIVO</Kicker>
        <span style={{ fontFamily: F.mono, fontSize: 30, color: C.muted, ...blurIn(f, 4) }}>23:47</span>
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, top: 200, height: 110 }}>
        <div style={{ position: "absolute", fontFamily: F.display, fontWeight: 900, fontSize: 70, color: C.text, opacity: titleSwap ? tween(f, 150, 155, 1, 0) : 1, filter: titleSwap ? `blur(${tween(f, 150, 155, 0, 10)}px)` : undefined }}>
          <span style={blurIn(f, 3, 5, 12)}>Respondeu </span>
          <span style={{ color: C.cyan, textShadow: `0 0 28px ${C.cyan}88`, ...blurIn(f, 7, 5, 12) }}>na hora.</span>
        </div>
        {titleSwap ? (
          <div style={{ position: "absolute", fontFamily: F.display, fontWeight: 900, fontSize: 70, color: C.text }}>
            <span style={blurIn(f, 155, 5, 12)}>Agendou </span>
            <span style={{ color: C.green, textShadow: `0 0 28px ${C.green}88`, ...blurIn(f, 159, 5, 12) }}>sozinho.</span>
          </div>
        ) : null}
      </div>

      <div
        style={{
          position: "absolute",
          left: 90,
          right: 90,
          top: 350,
          height: 840,
          borderRadius: 36,
          background: "linear-gradient(180deg, rgba(24,14,48,0.95), rgba(18,10,36,0.95))",
          border: `1px solid ${C.hair}`,
          boxShadow: "0 40px 120px rgba(0,0,0,0.55)",
          overflow: "hidden",
          transform: `translateY(${(1 - phoneIn) * 80}px)`,
          opacity: tween(f, 0, 6, 0, 1),
        }}
      >
        <div style={{ position: "relative", zIndex: 2, height: 110, display: "flex", alignItems: "center", gap: 20, padding: "0 32px", borderBottom: `1px solid ${C.hair}`, background: "#0e0820" }}>
          <div style={{ width: 64, height: 64, borderRadius: 99, background: `${C.green}22`, border: `2px solid ${C.green}`, display: "grid", placeItems: "center" }}>
            <Icon name="lu-bot.svg" size={36} color={C.green} />
          </div>
          <div>
            <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 34, color: C.text, lineHeight: 1.1 }}>Assistente IA</div>
            <div style={{ fontFamily: F.body, fontWeight: 500, fontSize: 28, color: C.green, lineHeight: 1.1 }}>● online agora</div>
          </div>
          <div style={{ marginLeft: "auto" }}>
            <Icon name="si-whatsapp.svg" size={48} color={C.green} />
          </div>
        </div>
        <div style={{ position: "absolute", left: 30, right: 30, top: 140, display: "flex", flexDirection: "column", gap: 22, transform: `translateY(${scroll}px)` }}>
          <Bubble m={MSGS[0]} f={f} />
          {f >= TYPING[0][0] && f < TYPING[0][1] ? <Typing f={f} from={TYPING[0][0]} to={TYPING[0][1]} /> : <Bubble m={MSGS[1]} f={f} />}
          <Bubble m={MSGS[2]} f={f} />
          {f >= TYPING[1][0] && f < TYPING[1][1] ? <Typing f={f} from={TYPING[1][0]} to={TYPING[1][1]} /> : <Bubble m={MSGS[3]} f={f} />}
        </div>
      </div>

      {/* calendar toast drops over the phone */}
      <div
        style={{
          position: "absolute",
          left: 130,
          right: 130,
          top: 1080,
          padding: "22px 28px",
          borderRadius: 22,
          background: "rgba(18,10,36,0.96)",
          border: `1px solid ${C.green}88`,
          boxShadow: `0 30px 80px rgba(0,0,0,0.6), 0 0 40px ${C.green}33`,
          display: "flex",
          alignItems: "center",
          gap: 20,
          transform: `translateY(${(1 - toast) * 160}px)`,
          opacity: tween(f, 168, 172, 0, 1),
        }}
      >
        <div style={{ width: 64, height: 64, borderRadius: 16, background: `${C.green}22`, display: "grid", placeItems: "center" }}>
          <Icon name="lu-check.svg" size={38} color={C.green} />
        </div>
        <div>
          <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 34, color: C.text }}>Agenda atualizada</div>
          <div style={{ fontFamily: F.mono, fontSize: 26, color: C.soft }}>lembrete marcado · qui 13:00</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
