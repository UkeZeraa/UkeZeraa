import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { blurIn, clamp, ease, pop, tween } from "../anim";
import { C, F } from "../theme";
import { Kicker, Words } from "../ui";

const STEPS = [
  { pt: "Cliente chama no WhatsApp", en: "Customer texts, any time", col: C.cyan },
  { pt: "IA entende o pedido", en: "An LLM reads the intent (OpenAI · Claude)", col: C.violetText },
  { pt: "Consulta a agenda e fecha", en: "Checks the calendar and books", col: C.magenta },
  { pt: "Lembrete e follow-up", en: "Reminders cut no-shows", col: C.green },
];
const TOP = 400;
const GAP = 168;
const X = 128; // node centre x
const START = 14;
const PER = 22; // frames per step

export const S3Flow: React.FC = () => {
  const f = useCurrentFrame();
  const lineP = interpolate(f, [START, START + PER * 3], [0, 1], { ...clamp, easing: ease.inOut });
  const lineLen = GAP * 3;
  const packetY = TOP + lineP * lineLen;
  const handoff = pop(f, 118, 14, 0.7);

  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 90, top: 120 }}>
        <Kicker f={f} at={0} color={C.violetText}>POR TRÁS DO AGENTE</Kicker>
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, top: 205 }}>
        <Words f={f} at={2} size={72} words={[["Como"], ["funciona", C.cyan]]} />
        <div style={{ fontFamily: F.body, fontStyle: "italic", fontWeight: 500, fontSize: 34, color: C.muted, marginTop: 6, ...blurIn(f, 10) }}>How it works, step by step</div>
      </div>

      {/* rail */}
      <div style={{ position: "absolute", left: X - 2, top: TOP, width: 4, height: lineLen, background: C.hair, borderRadius: 4 }} />
      <div
        style={{
          position: "absolute",
          left: X - 2,
          top: TOP,
          width: 4,
          height: lineLen,
          borderRadius: 4,
          background: `linear-gradient(180deg, ${C.cyan}, ${C.violet}, ${C.magenta}, ${C.green})`,
          transform: `scaleY(${lineP})`,
          transformOrigin: "50% 0%",
          boxShadow: `0 0 18px ${C.violet}`,
        }}
      />
      {/* travelling data packet */}
      <div
        style={{
          position: "absolute",
          left: X - 11,
          top: packetY - 11,
          width: 22,
          height: 22,
          borderRadius: 99,
          background: "#fff",
          boxShadow: `0 0 20px 8px ${C.cyan}, 0 0 60px 20px ${C.cyan}55`,
          opacity: interpolate(f, [START, START + 3, START + PER * 3, START + PER * 3 + 6], [0, 1, 1, 0], clamp),
        }}
      />

      {STEPS.map((s, i) => {
        const at = START + i * PER - 4;
        const lit = pop(f, at, 12, 0.6);
        const card = pop(f, at + 2, 15, 0.8);
        const y = TOP + i * GAP;
        return (
          <div key={s.pt}>
            <div
              style={{
                position: "absolute",
                left: X - 42,
                top: y - 42,
                width: 84,
                height: 84,
                borderRadius: 99,
                border: `3px solid ${lit > 0.05 ? s.col : C.hairStrong}`,
                background: C.ink,
                display: "grid",
                placeItems: "center",
                fontFamily: F.display,
                fontWeight: 900,
                fontSize: 36,
                color: lit > 0.05 ? s.col : C.muted,
                transform: `scale(${0.6 + lit * 0.4})`,
                boxShadow: lit > 0.05 ? `0 0 ${30 * lit}px ${s.col}aa` : undefined,
              }}
            >
              {i + 1}
            </div>
            <div
              style={{
                position: "absolute",
                left: 210,
                right: 90,
                top: y - 62,
                height: 124,
                padding: "0 30px",
                borderRadius: 22,
                border: `1px solid ${C.hairStrong}`,
                background: "rgba(24,14,48,0.85)",
                display: "flex",
                flexDirection: "column",
                justifyContent: "center",
                opacity: tween(f, at + 2, at + 7, 0, 1),
                transform: `translateX(${(1 - card) * 120}px)`,
                filter: `blur(${tween(f, at + 2, at + 8, 10, 0)}px)`,
              }}
            >
              <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 42, color: C.text, lineHeight: 1.05 }}>{s.pt}</div>
              <div style={{ fontFamily: F.body, fontWeight: 500, fontStyle: "italic", fontSize: 30, color: C.muted, marginTop: 4 }}>{s.en}</div>
            </div>
          </div>
        );
      })}

      {/* human hand-off: the lesson that builds trust */}
      <div
        style={{
          position: "absolute",
          left: 90,
          right: 90,
          top: 1050,
          padding: "22px 28px",
          borderRadius: 22,
          border: `2px dashed ${C.yellow}aa`,
          background: `${C.yellow}12`,
          display: "flex",
          alignItems: "center",
          gap: 20,
          opacity: tween(f, 118, 123, 0, 1),
          transform: `translateY(${(1 - handoff) * 40}px) scale(${0.92 + handoff * 0.08})`,
        }}
      >
        <div style={{ fontFamily: F.display, fontWeight: 900, fontSize: 40, color: C.yellow }}>!</div>
        <div>
          <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 38, color: C.text, lineHeight: 1.1 }}>
            Caso difícil? <span style={{ color: C.yellow }}>Passa pra um humano.</span>
          </div>
          <div style={{ fontFamily: F.body, fontStyle: "italic", fontWeight: 500, fontSize: 28, color: C.muted }}>Knowing when NOT to answer is what builds trust.</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
