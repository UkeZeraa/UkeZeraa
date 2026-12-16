import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ease, tween } from "../../anim";
import { P, PF } from "../theme";
import { fadeUp, MaskLine, Serif } from "../ui";

const STACK = ["n8n", "OpenAI", "Claude", "WhatsApp API", "Node.js", "Supabase"];

export const P5Proof: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(tween(f, 4, 28, 0, 24, ease.out));
  return (
    <AbsoluteFill style={{ background: P.paper }}>
      <div style={{ position: "absolute", left: 96, right: 96, top: 170 }}>
        <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 300, letterSpacing: "-0.07em", lineHeight: 0.9, color: P.ink, fontVariantNumeric: "tabular-nums" }}>
          {String(n).padStart(2, "0")}
          <span style={{ color: P.green, opacity: tween(f, 26, 32, 0, 1) }}>/7</span>
        </div>
        <div style={{ marginTop: 30, height: 2, background: P.ink, width: `${tween(f, 20, 44, 0, 100)}%` }} />
        <div style={{ marginTop: 40, fontFamily: PF.sans, fontWeight: 700, fontSize: 64, letterSpacing: "-0.045em", lineHeight: 1.05, color: P.ink }}>
          <MaskLine f={f} at={30}>Nenhuma mensagem</MaskLine>
          <MaskLine f={f} at={36}><Serif>sem resposta.</Serif></MaskLine>
        </div>
        <div style={{ marginTop: 18, fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: P.ink3, ...fadeUp(f, 44) }}>No message left on read.</div>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 1070, display: "flex", flexWrap: "wrap", gap: 14 }}>
        {STACK.map((s, i) => (
          <div key={s} style={{ padding: "14px 24px", borderRadius: 999, border: `1px solid ${P.line}`, background: P.card, fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: P.ink2, letterSpacing: "-0.01em", ...fadeUp(f, 50 + i * 3, 18, 12) }}>
            {s}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
