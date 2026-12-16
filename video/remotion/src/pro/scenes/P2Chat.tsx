import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../../anim";
import { Icon } from "../../ui";
import cues from "../cues.json";
import { P, PF } from "../theme";
import { fadeUp, ICONS, MaskLine, Ripple, Serif, Stroke, typed } from "../ui";

const K = cues.p2;
const MSG1 = "Oi! Tem horário amanhã?";
const SLOTS = ["10h", "14h", "16h30"];

const Ticks: React.FC<{ read: boolean }> = ({ read }) => <span style={{ color: read ? P.tick : "#8696a0", fontWeight: 700 }}>✓✓</span>;

const Bubble: React.FC<{ f: number; at: number; me: boolean; time: string; read?: boolean; children: React.ReactNode }> = ({ f, at, me, time, read, children }) => {
  if (f < at) return null;
  const s = pop(f, at, 16, 0.7);
  return (
    <div style={{ display: "flex", justifyContent: me ? "flex-end" : "flex-start", opacity: tween(f, at, at + 3, 0, 1), transform: `translateY(${(1 - s) * 26}px) scale(${0.92 + s * 0.08})`, transformOrigin: me ? "100% 100%" : "0% 100%" }}>
      <div style={{ maxWidth: 450, padding: "14px 18px 8px", borderRadius: me ? "20px 4px 20px 20px" : "4px 20px 20px 20px", background: me ? P.waOut : "#fff", boxShadow: "0 1px 1px rgba(0,0,0,0.08)" }}>
        <div style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 31, lineHeight: 1.25, color: P.ink, letterSpacing: "-0.01em" }}>{children}</div>
        <div style={{ textAlign: "right", fontFamily: PF.sans, fontSize: 20, color: "#667781", marginTop: 4 }}>
          {time} {me ? <Ticks read={!!read} /> : null}
        </div>
      </div>
    </div>
  );
};

const Typing: React.FC<{ f: number; from: number }> = ({ f, from }) => (
  <div style={{ display: "flex", justifyContent: "flex-start", opacity: tween(f, from, from + 3, 0, 1) }}>
    <div style={{ padding: "22px 24px", borderRadius: "4px 20px 20px 20px", background: "#fff", display: "flex", gap: 9 }}>
      {[0, 1, 2].map((i) => {
        const y = Math.max(0, Math.sin(((f - from) / 30) * Math.PI * 4 - i * 0.9));
        return <div key={i} style={{ width: 13, height: 13, borderRadius: 99, background: "#8696a0", opacity: 0.4 + 0.6 * y, transform: `translateY(${-y * 7}px)` }} />;
      })}
    </div>
  </div>
);

export const P2Chat: React.FC = () => {
  const f = useCurrentFrame();
  const aiTyping = (f >= K.aiTyping1[0] && f < K.aiTyping1[1]) || (f >= K.aiTyping2[0] && f < K.aiTyping2[1]);
  const draft = f < K.send1 ? typed(MSG1, f, K.type1[0], K.type1[1]) : "";
  const sendPress = interpolate(f, [K.send1 - 2, K.send1, K.send1 + 5], [0, 1, 0], clamp);
  const tapPress = interpolate(f, [K.tapChip - 2, K.tapChip, K.tapChip + 5], [0, 1, 0], clamp);
  const chosen = f >= K.tapChip;

  // camera: slow drift, punch-in on the booking reply, then release as the phone slides left for the agenda card
  const drift = interpolate(f, [0, 225], [1, 1.03], clamp);
  const punch = interpolate(f, [K.punch[0], K.punch[1], K.card - 2, K.card + 12], [0, 1, 1, 0], { ...clamp, easing: ease.inOut });
  const slideLeft = tween(f, K.card - 2, K.card + 14, 0, 1, ease.inOut);
  const phoneIn = pop(f, 0, 18, 0.9);
  const card = pop(f, K.card, 15, 0.8);
  const slot = tween(f, K.slotFill, K.slotFill + 8, 0, 1, ease.out);
  const bell = f >= K.bell ? Math.sin((f - K.bell) * 1.6) * Math.exp(-(f - K.bell) / 7) * 18 : 0;

  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, right: 96, top: 110, height: 220, zIndex: 5 }}>
        <div style={{ position: "absolute", fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
          <MaskLine f={f} at={2} out={K.swap}>Respondeu</MaskLine>
          <MaskLine f={f} at={8} out={K.swap + 3}><Serif>na hora.</Serif></MaskLine>
        </div>
        <div style={{ position: "absolute", fontFamily: PF.sans, fontWeight: 800, fontSize: 92, letterSpacing: "-0.05em", lineHeight: 1, color: P.ink }}>
          <MaskLine f={f} at={K.swap + 8}>Agendou</MaskLine>
          <MaskLine f={f} at={K.swap + 13}><Serif>sozinho.</Serif></MaskLine>
        </div>
      </div>

      <AbsoluteFill style={{ transform: `scale(${drift * (1 + punch * 0.08)})`, transformOrigin: "40% 80%" }}>
        <div
          style={{
            position: "absolute",
            left: 290 - slideLeft * 230,
            top: 360 + (1 - phoneIn) * 160,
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
            {/* header */}
            <div style={{ position: "relative", zIndex: 2, height: 150, background: P.green, display: "flex", alignItems: "flex-end", gap: 18, padding: "0 28px 22px" }}>
              <div style={{ width: 66, height: 66, borderRadius: 99, background: "#fff", display: "grid", placeItems: "center" }}>
                <Icon name="lu-bot.svg" size={36} color={P.green} />
              </div>
              <div>
                <div style={{ fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: "#fff", letterSpacing: "-0.01em" }}>Assistente · Sua Empresa</div>
                <div style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 22, color: P.greenText }}>{aiTyping ? "digitando…" : "online"}</div>
              </div>
            </div>

            {/* conversation */}
            <div style={{ position: "absolute", left: 22, right: 22, top: 172, display: "flex", flexDirection: "column", gap: 16 }}>
              <Bubble f={f} at={K.bubble1} me time="23:47" read={f >= K.ai1}>{MSG1}</Bubble>
              {f >= K.aiTyping1[0] && f < K.aiTyping1[1] ? <Typing f={f} from={K.aiTyping1[0]} /> : null}
              <Bubble f={f} at={K.ai1} me={false} time="23:47">
                Tenho sim! Qual horário fica melhor pra você?
                <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
                  {SLOTS.map((s, i) => {
                    const isPick = s === "14h";
                    const on = isPick && chosen;
                    return (
                      <div
                        key={s}
                        style={{
                          position: "relative",
                          padding: "10px 22px",
                          borderRadius: 999,
                          border: `2px solid ${P.green}`,
                          background: on ? P.green : "#fff",
                          color: on ? "#fff" : P.green,
                          fontWeight: 700,
                          fontSize: 28,
                          ...fadeUp(f, K.chips[i], 12, 8),
                          transform: `scale(${1 - (isPick ? tapPress * 0.08 : 0)})`,
                        }}
                      >
                        {s}
                        {isPick ? <Ripple x={46} y={26} t={f - K.tapChip} size={110} /> : null}
                      </div>
                    );
                  })}
                </div>
              </Bubble>
              <Bubble f={f} at={K.bubble2} me time="23:48" read={f >= K.ai2}>14h, por favor</Bubble>
              {f >= K.aiTyping2[0] && f < K.aiTyping2[1] ? <Typing f={f} from={K.aiTyping2[0]} /> : null}
              <Bubble f={f} at={K.ai2} me={false} time="23:48">
                Fechado! Amanhã às 14h. Te lembro 1h antes.
              </Bubble>
            </div>

            {/* input bar: the first message is typed here and sent */}
            <div style={{ position: "absolute", left: 18, right: 18, top: 850, height: 84, display: "flex", gap: 12, alignItems: "center" }}>
              <div style={{ flex: 1, height: 84, borderRadius: 999, background: "#fff", display: "flex", alignItems: "center", padding: "0 28px", fontFamily: PF.sans, fontSize: 30, color: draft ? P.ink : "#8696a0", letterSpacing: "-0.01em" }}>
                {draft || "Mensagem"}
                {draft && f < K.send1 ? <span style={{ width: 3, height: 34, background: P.green, marginLeft: 3, opacity: Math.floor(f / 4) % 2 ? 1 : 0.2 }} /> : null}
              </div>
              <div style={{ position: "relative", width: 84, height: 84, borderRadius: 99, background: P.green, display: "grid", placeItems: "center", transform: `scale(${1 - sendPress * 0.12})` }}>
                <svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M22 2 11 13" />
                  <path d="m22 2-7 20-4-9-9-4z" />
                </svg>
                <Ripple x={42} y={42} t={f - K.send1} size={130} />
              </div>
            </div>
          </div>
        </div>

        {/* the agenda the agent just updated */}
        <div
          style={{
            position: "absolute",
            left: 650,
            top: 690,
            width: 350,
            padding: "26px 28px",
            borderRadius: 28,
            background: P.card,
            border: `1px solid ${P.line}`,
            boxShadow: "0 30px 60px rgba(17,17,19,0.16)",
            opacity: tween(f, K.card, K.card + 4, 0, 1),
            transform: `translateX(${(1 - card) * 120}px) rotate(${(1 - card) * 5}deg)`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: PF.sans, fontWeight: 600, fontSize: 24, letterSpacing: "0.1em", textTransform: "uppercase", color: P.green }}>
            <Icon name="lu-calendar-days.svg" size={28} color={P.green} /> Agenda · Qui
          </div>
          {[
            ["13:00", "Ocupado", false],
            ["14:00", "Reservado", true],
            ["15:00", "Ocupado", false],
          ].map(([h, label, target]) => (
            <div key={h as string} style={{ marginTop: 14, display: "flex", alignItems: "center", gap: 14 }}>
              <div style={{ width: 86, fontFamily: PF.sans, fontWeight: 600, fontSize: 26, color: P.ink2, fontVariantNumeric: "tabular-nums" }}>{h}</div>
              <div style={{ position: "relative", flex: 1, height: 58, borderRadius: 14, background: target ? P.greenSoft : "#efede8", overflow: "hidden", display: "flex", alignItems: "center", padding: "0 16px" }}>
                {target ? <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${slot * 100}%`, background: P.green }} /> : null}
                <span style={{ position: "relative", fontFamily: PF.sans, fontWeight: 600, fontSize: 24, color: target ? (slot > 0.5 ? "#fff" : P.green) : P.ink3, opacity: target ? slot : 1 }}>{label}</span>
                {target ? <Stroke paths={ICONS.check} p={tween(f, K.check, K.check + 10, 0, 1)} size={32} color="#fff" width={3} style={{ position: "relative", marginLeft: "auto" }} /> : null}
              </div>
            </div>
          ))}
          <div style={{ marginTop: 18, height: 6, borderRadius: 6, background: P.greenSoft, overflow: "hidden" }}>
            <div style={{ width: `${tween(f, K.bar[0], K.bar[1], 0, 100)}%`, height: "100%", background: P.green }} />
          </div>
          <div style={{ marginTop: 12, display: "flex", alignItems: "center", gap: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 24, color: P.ink2, ...fadeUp(f, K.bell - 4, 8, 8) }}>
            <span style={{ display: "inline-block", transform: `rotate(${bell}deg)`, transformOrigin: "50% 10%" }}>
              <Stroke paths={ICONS.bell} p={1} size={28} color={P.green} width={2} />
            </span>
            Lembrete enviado às 13:00
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
