import { AbsoluteFill, interpolate } from "remotion";
import { clamp, PF, Theme, tween, useF } from "./kit";

/** Living background: slow drifting shapes (light) or dot grid + glow-free gradient (dark) */
export const Bg: React.FC<{ th: Theme; total: number }> = ({ th, total }) => {
  const f = useF();
  const k = f / total;
  return (
    <AbsoluteFill style={{ background: th.bg, overflow: "hidden" }}>
      {th.dark ? (
        <AbsoluteFill
          style={{
            backgroundImage: `radial-gradient(${th.line} 1.6px, transparent 1.6px)`,
            backgroundSize: "36px 36px",
            backgroundPosition: `${-f * 0.35}px ${-f * 0.2}px`,
            opacity: 0.55,
            maskImage: "radial-gradient(ellipse at 50% 40%, #000 30%, transparent 80%)",
            WebkitMaskImage: "radial-gradient(ellipse at 50% 40%, #000 30%, transparent 80%)",
          }}
        />
      ) : (
        <>
          <div style={{ position: "absolute", width: 900, height: 900, borderRadius: 9999, background: th.accentSoft, opacity: 0.55, left: 520 - k * 260, top: -460 + k * 120 }} />
          <div style={{ position: "absolute", width: 620, height: 620, borderRadius: 9999, background: th.accentSoft, opacity: 0.35, left: -300 + k * 200, top: 900 - k * 160 }} />
        </>
      )}
      {/* soft vignette for depth */}
      <AbsoluteFill style={{ background: th.dark ? "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)" : "radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(60,40,20,0.06) 100%)" }} />
    </AbsoluteFill>
  );
};

/** Series header + progress bar + signature */
export const Frame: React.FC<{ th: Theme; ep: number; total: number }> = ({ th, ep, total }) => {
  const f = useF();
  const p = f / total;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 72, right: 72, top: 46, display: "flex", alignItems: "center", justifyContent: "space-between", fontFamily: PF.sans, fontWeight: 700, fontSize: 24, letterSpacing: "0.08em", textTransform: "uppercase", color: th.muted, opacity: tween(f, 0, 10, 0, 1) }}>
        <span>
          IA sem hype <span style={{ color: th.accent }}>·</span> EP {String(ep).padStart(2, "0")}
        </span>
        <span style={{ letterSpacing: "0.02em", textTransform: "none", fontWeight: 600 }}>Felipe Holanda</span>
      </div>
      <div style={{ position: "absolute", left: 72, right: 72, top: 86, height: 4, borderRadius: 4, background: th.line }}>
        <div style={{ width: `${p * 100}%`, height: "100%", borderRadius: 4, background: th.accent }} />
      </div>
    </AbsoluteFill>
  );
};

type Cap = { from: number; to: number; text: string };

/** Burned-in captions, word-by-word highlight (LinkedIn autoplays muted) */
export const Captions: React.FC<{ th: Theme; caps: Cap[] }> = ({ th, caps }) => {
  const f = useF();
  // split each caption into chunks of up to ~44 chars, sharing its time proportionally
  const chunks: Cap[] = [];
  caps.forEach((c) => {
    const words = c.text.split(" ");
    const groups: string[][] = [[]];
    words.forEach((w) => {
      const g = groups[groups.length - 1];
      if ((g.join(" ") + " " + w).length > 44 && g.length) groups.push([w]);
      else g.push(w);
    });
    const total = c.text.length;
    let acc = 0;
    groups.forEach((g) => {
      const len = g.join(" ").length + 1;
      const a = c.from + ((c.to - c.from) * acc) / total;
      acc += len;
      const b = c.from + ((c.to - c.from) * Math.min(acc, total)) / total;
      chunks.push({ from: a, to: b, text: g.join(" ") });
    });
  });
  const cur = chunks.find((c, i) => f >= c.from && f < (chunks[i + 1]?.from ?? c.to + 12) && f < c.to + 12);
  if (!cur) return null;
  const words = cur.text.split(" ");
  const total = cur.text.length;
  let acc = 0;
  const appear = tween(f, cur.from, cur.from + 5, 0, 1);
  return (
    <div style={{ position: "absolute", left: 72, right: 72, top: 1118, display: "flex", justifyContent: "center" }}>
      <div style={{ maxWidth: 936, padding: "16px 26px", borderRadius: 22, background: th.dark ? "rgba(255,255,255,0.08)" : "rgba(17,17,19,0.88)", backdropFilter: "blur(8px)", textAlign: "center", opacity: appear, transform: `translateY(${(1 - appear) * 10}px)` }}>
        <span style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 38, lineHeight: 1.22, letterSpacing: "-0.02em" }}>
          {words.map((w, i) => {
            const wFrom = cur.from + ((cur.to - cur.from) * acc) / total;
            acc += w.length + 1;
            const said = f >= wFrom;
            const now = said && f < wFrom + ((cur.to - cur.from) * (w.length + 1)) / total;
            return (
              <span key={i} style={{ color: now ? th.accent : said ? "#ffffff" : "rgba(255,255,255,0.42)", filter: now && !th.dark ? "brightness(1.35)" : undefined }}>
                {w}{" "}
              </span>
            );
          })}
        </span>
      </div>
    </div>
  );
};

export const fadeOutEnd = (f: number, total: number) => interpolate(f, [total - 12, total], [1, 0], clamp);
