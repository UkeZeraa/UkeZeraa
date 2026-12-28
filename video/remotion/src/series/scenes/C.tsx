import { AbsoluteFill, interpolate } from "remotion";
import { Card, clamp, ease, fade, Ico, PF, pop, RiseWords, SP, stamp, Tag, tween, useF } from "../kit";

const W = { position: "absolute" as const, left: 72, right: 72 };

/** Step number + title, shared by the three cost tips */
const Head: React.FC<SP & { f: number }> = ({ s, th, f }) => (
  <div style={{ ...W, top: 150, display: "flex", alignItems: "flex-start", gap: 28 }}>
    <div style={{ fontFamily: PF.serif, fontStyle: "italic", fontSize: 150, lineHeight: 0.8, color: th.accent, ...fade(f, 0, 30, 12) }}>{s.props.n}</div>
    <div style={{ paddingTop: 10 }}>
      <RiseWords text={s.props.title} f={f} at={3} th={th} size={70} />
    </div>
  </div>
);

/** COUNTDOWN: 2026 flips to 2027, gold sparks */
export const Countdown: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const flip = s.beats.flip;
  const fp = tween(f, flip, flip + 12, 0, 1, ease.inOut);
  const sparks = Array.from({ length: 18 }, (_, i) => i);
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 170 }}>
        <Tag text={s.props.eyebrow} th={th} f={f} />
      </div>
      <div style={{ ...W, top: 270, height: 300, perspective: 1200, display: "flex", justifyContent: "center" }}>
        {[s.props.from, s.props.to].map((y: string, k: number) => (
          <div key={y} style={{ position: "absolute", fontFamily: PF.sans, fontWeight: 800, fontSize: 280, letterSpacing: "-0.07em", lineHeight: 1, color: k ? th.accent : th.ink, backfaceVisibility: "hidden", transform: `rotateX(${k ? (1 - fp) * -90 : fp * 90}deg)`, transformOrigin: "50% 100%", opacity: k ? fp : Math.max(0, 1 - fp * 2) }}>
            {y}
          </div>
        ))}
        {sparks.map((i) => {
          const a = (i / sparks.length) * Math.PI * 2;
          const t = tween(f, flip + 6, flip + 30, 0, 1, ease.out);
          const r = 120 + t * 360;
          return <div key={i} style={{ position: "absolute", left: 468 + Math.cos(a) * r, top: 150 + Math.sin(a) * r * 0.55, width: 10, height: 10, borderRadius: 9, background: th.accent, opacity: f > flip + 6 ? 1 - t : 0 }} />;
        })}
      </div>
      <div style={{ ...W, top: 640 }}>
        <RiseWords text={s.props.title} f={f} at={s.beats.title + 4} th={th} size={84} />
        <div style={{ marginTop: 24, fontFamily: PF.sans, fontWeight: 500, fontSize: 32, color: th.muted, ...fade(f, s.beats.title + 20) }}>{s.props.sub}</div>
      </div>
    </AbsoluteFill>
  );
};

/** ROUTER: messages flow in; most go to the light model, one escalates to the big one */
export const Router: React.FC<SP> = ({ s, th, ep }) => {
  const f = useF();
  const flow = s.beats.flow, big = s.beats.big;
  const node = (x: number, y: number, label: string, size: number, on: number, accent: boolean) => (
    <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: 34, background: accent ? th.accent : th.card, border: `2px solid ${th.accent}`, display: "grid", placeItems: "center", transform: `scale(${0.9 + on * 0.1})` }}>
      <div style={{ textAlign: "center" }}>
        <Ico name="bot" size={size * 0.42} color={accent ? "#fff" : th.accent} w={1.8} />
        <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 24, color: accent ? "#fff" : th.ink, marginTop: 4 }}>{label}</div>
      </div>
    </div>
  );
  const packets = Array.from({ length: 9 }, (_, i) => i);
  return (
    <AbsoluteFill>
      <Head s={s} th={th} ep={ep} f={f} />
      <svg style={{ position: "absolute", left: 0, top: 0 }} width="1080" height="1350">
        <path d="M 160 700 L 440 700" stroke={th.line} strokeWidth="6" />
        <path d="M 440 700 C 560 700, 620 560, 800 560" stroke={th.line} strokeWidth="6" fill="none" />
        <path d="M 440 700 C 560 700, 620 860, 800 860" stroke={th.line} strokeWidth="6" fill="none" />
      </svg>
      <div style={{ position: "absolute", left: 90, top: 640, ...fade(f, 4) }}>
        <Ico name="chat" size={110} color={th.ink} w={1.6} />
      </div>
      <div style={{ position: "absolute", left: 380, top: 640, width: 120, height: 120, borderRadius: 99, background: th.ink, color: th.bg, display: "grid", placeItems: "center", fontFamily: PF.sans, fontWeight: 800, fontSize: 24, ...fade(f, 6) }}>triagem</div>
      {node(850, 560, s.props.small, 200, tween(f, flow, flow + 10, 0, 1), true)}
      {node(850, 860, s.props.big, 200, tween(f, big, big + 8, 0, 1), f >= big)}
      {packets.map((i) => {
        const t0 = flow + i * 7;
        const p = tween(f, t0, t0 + 22, 0, 1, ease.inOut);
        const toBig = i === 6;
        if (f < t0 || p >= 1) return null;
        const x = p < 0.45 ? 160 + (p / 0.45) * 280 : 440 + ((p - 0.45) / 0.55) * 360;
        const y = p < 0.45 ? 700 : 700 + (toBig ? 160 : -140) * Math.sin(((p - 0.45) / 0.55) * Math.PI * 0.5);
        return <div key={i} style={{ position: "absolute", left: x - 12, top: y - 12, width: 24, height: 24, borderRadius: 9, background: toBig ? "#d64040" : th.accent }} />;
      })}
      <div style={{ ...W, top: 1000, display: "flex", gap: 18, fontFamily: PF.sans, fontWeight: 700, fontSize: 30, ...fade(f, big, 20, 10) }}>
        <span style={{ padding: "12px 22px", borderRadius: 999, background: th.accentSoft, color: th.accent }}>8 de 9 → modelo leve</span>
        <span style={{ padding: "12px 22px", borderRadius: 999, background: "rgba(214,64,64,0.12)", color: "#d64040" }}>1 → modelo grande</span>
      </div>
    </AbsoluteFill>
  );
};

/** COMPRESS: a long history collapses into a short summary; the context meter drops */
export const Compress: React.FC<SP> = ({ s, th, ep }) => {
  const f = useF();
  const sq = tween(f, s.beats.squash, s.beats.squash + 16, 0, 1, ease.inOut);
  const meter = interpolate(f, [s.beats.meter, s.beats.meter + 18], [0.92, 0.28], { ...clamp, easing: ease.out });
  const bars = Array.from({ length: 10 }, (_, i) => i);
  return (
    <AbsoluteFill>
      <Head s={s} th={th} ep={ep} f={f} />
      <div style={{ position: "absolute", left: 72, width: 560, top: 380 }}>
        {bars.map((i) => {
          const keep = i === 2 || i === 6 || i === 9;
          const y = keep ? (i === 2 ? 0 : i === 6 ? 1 : 2) * 64 : i * 52;
          const yy = interpolate(sq, [0, 1], [i * 52, y]);
          return (
            <div key={i} style={{ position: "absolute", left: (i % 2) * 60, top: yy, height: 40, width: keep ? 420 + sq * 60 : 380 - (i % 3) * 50, borderRadius: 12, background: keep ? th.accent : th.line, opacity: (keep ? 0.35 + sq * 0.65 : 1 - sq) * tween(f, 2 + i * 1.5, 10 + i * 1.5, 0, 1) }} />
          );
        })}
        <div style={{ position: "absolute", top: 230, left: 0, fontFamily: PF.sans, fontWeight: 800, fontSize: 36, color: th.accent, opacity: sq }}>Resumo: só o que importa</div>
      </div>
      <Card th={th} style={{ position: "absolute", right: 72, top: 380, width: 280, height: 560, padding: 26, display: "flex", flexDirection: "column", alignItems: "center", gap: 16, ...fade(f, 6, 30, 12) }}>
        <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 24, letterSpacing: "0.06em", textTransform: "uppercase", color: th.muted, textAlign: "center" }}>Contexto enviado</div>
        <div style={{ position: "relative", flex: 1, width: 90, borderRadius: 20, background: th.line, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: `${meter * 100}%`, background: meter > 0.6 ? "#d64040" : th.accent }} />
        </div>
        <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 44, color: meter > 0.6 ? "#d64040" : th.accent }}>{meter > 0.6 ? "alto" : "enxuto"}</div>
      </Card>
    </AbsoluteFill>
  );
};

/** CACHE: the same question twice; the second one is served from cache instantly */
export const Cache: React.FC<SP> = ({ s, th, ep }) => {
  const f = useF();
  const { first, second, hit } = s.beats;
  const row = (at: number, label: string, cached: boolean) => {
    const p = pop(f, at, 15, 0.8);
    return (
      <Card th={th} style={{ padding: "26px 30px", display: "flex", alignItems: "center", gap: 22, opacity: tween(f, at, at + 5, 0, 1), transform: `translateX(${(1 - p) * -80}px)` }}>
        <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 28, color: th.muted, width: 90 }}>{label}</div>
        <div style={{ flex: 1, fontFamily: PF.sans, fontWeight: 600, fontSize: 34, color: th.ink }}>“{s.props.q}”</div>
        {cached ? (
          f >= hit ? (
            <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "12px 20px", borderRadius: 999, background: th.accent, color: th.bg, fontFamily: PF.sans, fontWeight: 800, fontSize: 28, ...stamp(f, hit) }}>
              <Ico name="zap" size={30} color={th.bg} w={2.4} /> cache
            </div>
          ) : null
        ) : (
          <div style={{ padding: "12px 20px", borderRadius: 999, background: th.line, color: th.ink, fontFamily: PF.sans, fontWeight: 700, fontSize: 28, ...fade(f, at + 10, 10, 8) }}>modelo</div>
        )}
      </Card>
    );
  };
  return (
    <AbsoluteFill>
      <Head s={s} th={th} ep={ep} f={f} />
      <div style={{ ...W, top: 420, display: "flex", flexDirection: "column", gap: 24 }}>
        {row(first, "1ª vez", false)}
        {row(second, "2ª vez", true)}
      </div>
      <div style={{ ...W, top: 780, display: "flex", gap: 22, ...fade(f, hit + 4, 20, 10) }}>
        <div style={{ flex: 1, padding: "26px 28px", borderRadius: 24, border: `2px solid ${th.line}`, fontFamily: PF.sans, fontWeight: 700, fontSize: 34, color: th.muted }}>1ª: paga o modelo</div>
        <div style={{ flex: 1, padding: "26px 28px", borderRadius: 24, background: th.accent, fontFamily: PF.sans, fontWeight: 800, fontSize: 34, color: th.bg }}>2ª: sai do cache ⚡</div>
      </div>
    </AbsoluteFill>
  );
};

/** LESSON: big number, title and a small living visual per lesson */
export const Lesson: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { v, v2 } = s.beats;
  const kind = s.props.visual;
  const vis = () => {
    if (kind === "review") {
      const lines = [0.8, 0.6, 0.9, 0.5, 0.7];
      return (
        <Card th={th} style={{ padding: 30, ...fade(f, v, 30, 12) }}>
          {lines.map((w, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 14 }}>
              <span style={{ width: 28, fontFamily: "monospace", fontSize: 22, color: th.muted }}>{i + 1}</span>
              <div style={{ height: 18, width: `${w * 70}%`, borderRadius: 8, background: i === 2 ? th.accentSoft : th.line, transform: `scaleX(${tween(f, v + i * 3, v + i * 3 + 10, 0, 1)})`, transformOrigin: "0 50%" }} />
            </div>
          ))}
          <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 10, ...fade(f, v2, 16, 10) }}>
            <div style={{ width: 60, height: 60, borderRadius: 99, background: th.ink, display: "grid", placeItems: "center" }}>
              <Ico name="eye" size={34} color={th.card} w={2} />
            </div>
            <span style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 34, color: th.ink }}>Revisado por gente</span>
            <div style={{ marginLeft: "auto", ...stamp(f, v2) }}>
              <Ico name="check" size={54} color={th.accent} w={3} />
            </div>
          </div>
        </Card>
      );
    }
    if (kind === "tests") {
      const tests = ["cria pedido", "calcula frete", "valida cupom", "aplica permissão", "envia lembrete"];
      return (
        <Card th={th} style={{ padding: 30, ...fade(f, v, 30, 12) }}>
          {tests.map((t, i) => {
            const at = v + 6 + i * 5;
            const ok = f >= at;
            return (
              <div key={t} style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 14, fontFamily: "monospace", fontSize: 30, color: ok ? th.ink : th.muted }}>
                <div style={{ width: 40, height: 40, borderRadius: 10, background: ok ? th.accent : th.line, display: "grid", placeItems: "center" }}>
                  {ok ? <Ico name="check" size={28} color="#fff" w={3} /> : null}
                </div>
                {t}
              </div>
            );
          })}
          <div style={{ marginTop: 6, display: "inline-flex", alignItems: "center", gap: 12, padding: "12px 22px", borderRadius: 999, background: th.accent, color: "#fff", fontFamily: PF.sans, fontWeight: 800, fontSize: 30, ...fade(f, v2, 16, 10) }}>
            5/5 passando · pode subir
          </div>
        </Card>
      );
    }
    // focus: repetitive tasks get crossed off, "produto" grows
    const tasks = ["formatar planilha", "copiar e colar dados", "responder a mesma dúvida", "boilerplate"];
    return (
      <div style={{ display: "flex", gap: 24 }}>
        <Card th={th} style={{ flex: 1, padding: 28, ...fade(f, v, 30, 12) }}>
          {tasks.map((t, i) => {
            const at = v + 4 + i * 5;
            const x = tween(f, at, at + 8, 0, 1);
            return (
              <div key={t} style={{ position: "relative", marginBottom: 16, fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: th.muted, opacity: 1 - x * 0.5, width: "fit-content" }}>
                {t}
                <div style={{ position: "absolute", left: -4, right: -4, top: "54%", height: 4, background: th.accent, transform: `scaleX(${x})`, transformOrigin: "0 50%" }} />
              </div>
            );
          })}
        </Card>
        <div style={{ flex: 1, borderRadius: 28, background: th.accent, display: "grid", placeItems: "center", transform: `scale(${0.6 + pop(f, v2, 14, 0.7) * 0.4})`, opacity: tween(f, v2, v2 + 5, 0, 1) }}>
          <div style={{ textAlign: "center", color: "#fff" }}>
            <Ico name="target" size={110} color="#fff" w={1.6} p={tween(f, v2, v2 + 18, 0, 1)} />
            <div style={{ marginTop: 12, fontFamily: PF.serif, fontStyle: "italic", fontSize: 70 }}>produto</div>
          </div>
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 150, display: "flex", alignItems: "flex-start", gap: 30 }}>
        <div style={{ fontFamily: PF.serif, fontStyle: "italic", fontSize: 190, lineHeight: 0.8, color: th.accent, ...fade(f, 0, 30, 12) }}>{s.props.n}</div>
        <div style={{ paddingTop: 16 }}>
          <RiseWords text={s.props.title} f={f} at={s.beats.title} th={th} size={66} />
        </div>
      </div>
      <div style={{ ...W, top: 520 }}>{vis()}</div>
    </AbsoluteFill>
  );
};

export const SCENES_C = { countdown: Countdown, router: Router, compress: Compress, cache: Cache, lesson: Lesson };
