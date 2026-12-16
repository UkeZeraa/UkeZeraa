import { AbsoluteFill, useCurrentFrame } from "remotion";
import { blurIn, pop, tween, ease } from "../anim";
import { C, F } from "../theme";

const STACK = ["n8n", "OpenAI", "Claude", "WhatsApp API", "Node.js", "Supabase", "Next.js"];

export const S5Proof: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(tween(f, 4, 30, 0, 24, ease.out));
  const slash = pop(f, 30, 10, 0.6);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 0, right: 0, top: 230, textAlign: "center" }}>
        <div style={{ fontFamily: F.display, fontWeight: 900, fontSize: 260, lineHeight: 1, color: C.text, letterSpacing: "-0.03em" }}>
          <span style={{ color: C.cyan, textShadow: `0 0 50px ${C.cyan}88` }}>{String(n).padStart(2, "0")}</span>
          <span style={{ display: "inline-block", color: C.magenta, textShadow: `0 0 50px ${C.magenta}88`, transform: `scale(${slash})`, opacity: tween(f, 30, 33, 0, 1) }}>/7</span>
        </div>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 56, color: C.text, marginTop: 34, ...blurIn(f, 36, 6, 10) }}>
          Nenhuma mensagem <span style={{ color: C.green }}>sem resposta.</span>
        </div>
        <div style={{ fontFamily: F.body, fontStyle: "italic", fontWeight: 500, fontSize: 34, color: C.muted, marginTop: 8, ...blurIn(f, 40, 6, 10) }}>
          No message left on read.
        </div>
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, top: 840, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 16 }}>
        {STACK.map((s, i) => {
          const p = pop(f, 46 + i * 3, 12, 0.6);
          return (
            <div
              key={s}
              style={{
                padding: "16px 26px",
                borderRadius: 999,
                background: C.panel,
                border: `1px solid ${C.hairStrong}`,
                fontFamily: F.mono,
                fontSize: 32,
                color: C.soft,
                transform: `translateY(${(1 - p) * 40}px) scale(${0.7 + p * 0.3})`,
                opacity: tween(f, 46 + i * 3, 50 + i * 3, 0, 1),
              }}
            >
              {s}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
