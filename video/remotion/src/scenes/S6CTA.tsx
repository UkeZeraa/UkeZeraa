import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { blurIn, clamp, pop, tween } from "../anim";
import { C, F } from "../theme";
import { Icon, Words } from "../ui";

const NAME = "KAIQUE PIRES";

export const S6CTA: React.FC = () => {
  const f = useCurrentFrame();
  const btn = pop(f, 46, 11, 0.6);
  const shine = interpolate(f, [62, 84], [-30, 130], clamp);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 90, right: 90, top: 180 }}>
        <Words f={f} at={0} size={78} words={[["Quer"], ["isso"], ["no"], ["\n"], ["seu"], ["negócio?", C.cyan]]} />
      </div>

      <div style={{ position: "absolute", left: 90, right: 90, top: 520 }}>
        <div style={{ height: 2, background: `linear-gradient(90deg, ${C.magenta}, ${C.cyan}, rgba(0,0,0,0))`, transform: `scaleX(${tween(f, 14, 34, 0, 1)})`, transformOrigin: "0% 50%" }} />
        <div style={{ marginTop: 40, fontFamily: F.display, fontWeight: 900, fontSize: 96, letterSpacing: "0.02em", color: C.text, whiteSpace: "nowrap" }}>
          {NAME.split("").map((ch, i) => (
            <span key={i} style={{ display: "inline-block", minWidth: ch === " " ? 34 : undefined, ...blurIn(f, 18 + i * 1.5, 5, 10) }}>
              {ch}
            </span>
          ))}
        </div>
        <div style={{ marginTop: 18, fontFamily: F.body, fontWeight: 700, fontSize: 42, color: C.soft, ...blurIn(f, 36) }}>
          Dev <span style={{ color: C.magenta }}>UkeZaraa</span> · Ascend Digital
        </div>
      </div>

      <div
        style={{
          position: "absolute",
          left: 90,
          right: 90,
          top: 870,
          height: 140,
          borderRadius: 26,
          background: C.green,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 22,
          overflow: "hidden",
          transform: `scale(${0.6 + btn * 0.4})`,
          opacity: tween(f, 46, 50, 0, 1),
          boxShadow: `0 0 60px ${C.green}66`,
        }}
      >
        <Icon name="si-whatsapp.svg" size={56} color={C.ink} />
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 50, color: C.ink }}>Comenta “IA” que eu te mostro</div>
        <div style={{ position: "absolute", top: -40, bottom: -40, width: 120, left: `${shine}%`, background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.65), rgba(255,255,255,0))", transform: "skewX(-20deg)" }} />
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, top: 1040, textAlign: "center", fontFamily: F.body, fontStyle: "italic", fontWeight: 500, fontSize: 32, color: C.muted, ...blurIn(f, 56) }}>
        Comment “AI” and I’ll show you how it works.
      </div>
    </AbsoluteFill>
  );
};
