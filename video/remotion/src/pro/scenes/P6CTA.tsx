import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { clamp, ease, pop, tween } from "../../anim";
import { Icon } from "../../ui";
import cues from "../cues.json";
import { P, PF } from "../theme";
import { Cursor, fadeUp, MaskLine, Ripple, Serif, typed } from "../ui";

const K = cues.p6;

export const P6CTA: React.FC = () => {
  const f = useCurrentFrame();
  const btn = pop(f, K.button, 16, 0.8);
  const press = interpolate(f, [K.click - 2, K.click, K.click + 6], [0, 1, 0], clamp);
  const cx = interpolate(f, K.cursor, [980, 560], { ...clamp, easing: ease.inOut });
  const cy = interpolate(f, K.cursor, [1280, 950], { ...clamp, easing: ease.inOut });
  const comment = pop(f, K.comment, 16, 0.8);
  const sent = f >= K.sendComment;
  const name = "Kaique Pires";
  return (
    <AbsoluteFill style={{ background: P.ink }}>
      <div style={{ position: "absolute", left: 96, right: 96, top: 140, fontFamily: PF.sans, fontWeight: 800, fontSize: 96, letterSpacing: "-0.05em", lineHeight: 1, color: "#fff" }}>
        <MaskLine f={f} at={K.title[0]}>Quer isso no</MaskLine>
        <MaskLine f={f} at={K.title[1]}>seu <Serif color="#7fd6a4">negócio?</Serif></MaskLine>
      </div>

      <div style={{ position: "absolute", left: 96, right: 96, top: 510 }}>
        <div style={{ height: 1, background: "#2c2c31" }}>
          <div style={{ width: `${tween(f, K.line[0], K.line[1], 0, 100)}%`, height: "100%", background: "#fff" }} />
        </div>
        <div style={{ marginTop: 40, fontFamily: PF.sans, fontWeight: 700, fontSize: 66, letterSpacing: "-0.04em", color: "#fff" }}>
          {name.split("").map((ch, i) => (
            <span key={i} style={{ display: "inline-block", whiteSpace: "pre", ...fadeUp(f, K.name + i * 0.8, 20, 10) }}>{ch}</span>
          ))}
        </div>
        <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 500, fontSize: 34, color: "#a9a8ae", letterSpacing: "-0.01em", ...fadeUp(f, K.role) }}>
          IA e automação para negócios · Ascend Digital
        </div>
      </div>

      <div style={{ position: "absolute", left: 96, right: 96, top: 830, height: 128, borderRadius: 999, background: "#fff", display: "flex", alignItems: "center", justifyContent: "center", gap: 20, overflow: "hidden", opacity: tween(f, K.button, K.button + 4, 0, 1), transform: `translateY(${(1 - btn) * 40}px) scale(${(0.96 + btn * 0.04) * (1 - press * 0.04)})` }}>
        <Icon name="si-whatsapp.svg" size={50} color={P.green} />
        <span style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 44, letterSpacing: "-0.03em", color: P.ink }}>Comente “IA” e eu te mostro</span>
        <Ripple x={464} y={64} t={f - K.click} size={300} color={P.green} />
      </div>

      {/* the comment the viewer is invited to leave */}
      <div style={{ position: "absolute", left: 96, right: 96, top: 1000, padding: "22px 26px", borderRadius: 24, background: "#1c1c20", border: "1px solid #2c2c31", display: "flex", alignItems: "center", gap: 20, opacity: tween(f, K.comment, K.comment + 4, 0, 1), transform: `translateY(${(1 - comment) * 40}px)` }}>
        <div style={{ width: 64, height: 64, borderRadius: 99, background: "#2f2f35", display: "grid", placeItems: "center", fontFamily: PF.sans, fontWeight: 700, fontSize: 26, color: "#a9a8ae" }}>Você</div>
        <div style={{ flex: 1, fontFamily: PF.sans, fontWeight: 600, fontSize: 40, color: "#fff" }}>
          {typed("IA", f, K.typeIA[0], K.typeIA[1])}
          {!sent ? <span style={{ display: "inline-block", width: 3, height: 40, background: "#7fd6a4", marginLeft: 4, verticalAlign: "middle", opacity: Math.floor(f / 4) % 2 ? 1 : 0.2 }} /> : null}
        </div>
        <div style={{ padding: "14px 24px", borderRadius: 999, background: sent ? P.green : "#2f2f35", fontFamily: PF.sans, fontWeight: 700, fontSize: 28, color: "#fff" }}>{sent ? "Enviado ✓" : "Comentar"}</div>
      </div>
      <div style={{ position: "absolute", left: 96, right: 96, top: 1200, textAlign: "center", fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: "#77767d", ...fadeUp(f, 100) }}>
        Comment “AI” and I’ll show you how it works.
      </div>

      <Cursor x={cx} y={cy} press={press} opacity={interpolate(f, [K.cursor[0], K.cursor[0] + 4, K.comment + 10, K.comment + 18], [0, 1, 1, 0], clamp)} dark />
    </AbsoluteFill>
  );
};
