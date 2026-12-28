import { AbsoluteFill, interpolate } from "remotion";
import { Card, clamp, ease, fade, Ico, PF, pop, RiseWords, SP, stamp, Tag, tokenize, tween, useF } from "../kit";

const W = { position: "absolute" as const, left: 72, right: 72 };

/** HOOK: giant faded episode number, title rising word by word, EN subtitle, punch-in */
export const Hook: React.FC<SP> = ({ s, th, ep }) => {
  const f = useF();
  const t0 = s.beats.title;
  const zoom = interpolate(f, [0, s.dur], [1.04, 1], clamp);
  return (
    <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
      <div style={{ position: "absolute", right: 40, top: 150, fontFamily: PF.serif, fontStyle: "italic", fontSize: 520, lineHeight: 1, color: th.accent, opacity: 0.09 * tween(f, 0, 20, 0, 1), transform: `translateY(${(1 - tween(f, 0, 30, 0, 1)) * 60}px)` }}>
        {String(ep).padStart(2, "0")}
      </div>
      <div style={{ ...W, top: 300 }}>
        <Tag text={s.props.eyebrow} th={th} f={f} at={t0 - 2} />
        <div style={{ marginTop: 34 }}>
          <RiseWords text={s.props.title} f={f} at={t0} th={th} size={104} stagger={2.6} lh={1.0} />
        </div>
        <div style={{ marginTop: 34, fontFamily: PF.sans, fontWeight: 500, fontSize: 32, color: th.muted, letterSpacing: "-0.01em", ...fade(f, t0 + 16) }}>{s.props.sub}</div>
        <div style={{ marginTop: 40, height: 4, width: 160, borderRadius: 4, background: th.accent, transform: `scaleX(${tween(f, t0 + 10, t0 + 30, 0, 1)})`, transformOrigin: "0 50%" }} />
      </div>
    </AbsoluteFill>
  );
};

/** CONTRAST: two cards; the first gets crossed out when the second lands */
export const Contrast: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { a, b } = s.props;
  const bA = s.beats.a, bB = s.beats.b;
  const dim = tween(f, bB, bB + 10, 0, 1);
  const pa = pop(f, bA, 15, 0.8), pb = pop(f, bB, 13, 0.7);
  const row = (x: any, p: number, at: number, bad: boolean) => (
    <Card th={th} style={{ padding: "40px 44px", display: "flex", alignItems: "center", gap: 34, opacity: tween(f, at, at + 5, 0, 1), transform: `translateY(${(1 - p) * 60}px) scale(${0.95 + p * 0.05})` }}>
      <div style={{ flex: "none", width: 120, height: 120, borderRadius: 32, background: bad ? "rgba(214,64,64,0.1)" : th.accentSoft, display: "grid", placeItems: "center" }}>
        <Ico name={x.icon} p={tween(f, at, at + 16, 0, 1)} size={64} color={bad ? "#d64040" : th.accent} w={1.8} />
      </div>
      <div>
        <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 28, letterSpacing: "0.08em", textTransform: "uppercase", color: th.muted }}>{x.label}</div>
        <div style={{ marginTop: 8, fontFamily: PF.sans, fontWeight: 800, fontSize: 62, letterSpacing: "-0.04em", color: th.ink, lineHeight: 1.02 }}>{x.text}</div>
      </div>
    </Card>
  );
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 230, display: "flex", flexDirection: "column", gap: 34 }}>
        <div style={{ position: "relative", opacity: 1 - dim * 0.45, filter: `grayscale(${dim})` }}>
          {row(a, pa, bA, false)}
          <div style={{ position: "absolute", left: 30, right: 30, top: "50%", height: 6, borderRadius: 6, background: "#d64040", transform: `scaleX(${dim})`, transformOrigin: "0 50%" }} />
        </div>
        {row(b, pb, bB, true)}
      </div>
    </AbsoluteFill>
  );
};

/** CHAT: messages land as the narrator mentions them, then a verdict stamp */
export const Chat: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { msgs, verdict, tag, title } = s.props;
  const vb = s.beats.verdict;
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 150 }}>
        <Tag text={tag} th={th} f={f} />
        <div style={{ marginTop: 24 }}>
          <RiseWords text={title} f={f} at={3} th={th} size={70} />
        </div>
      </div>
      <Card th={th} style={{ position: "absolute", left: 72, right: 72, top: 430, height: 620, padding: "0 0 28px", overflow: "hidden" }}>
        <div style={{ height: 92, display: "flex", alignItems: "center", gap: 18, padding: "0 30px", background: th.accent, color: "#fff" }}>
          <div style={{ width: 54, height: 54, borderRadius: 99, background: "rgba(255,255,255,0.2)", display: "grid", placeItems: "center" }}>
            <Ico name="bot" size={32} color="#fff" w={2} />
          </div>
          <div style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 30 }}>Assistente virtual</div>
          <div style={{ marginLeft: "auto", fontFamily: PF.sans, fontWeight: 500, fontSize: 24, opacity: 0.85 }}>
            {msgs.some((m: any, k: number) => m.who === "bot" && f >= s.beats[`typing${k}`] && f < s.beats[`msg${k}`]) ? "digitando…" : "online"}
          </div>
        </div>
        <div style={{ padding: "26px 28px", display: "flex", flexDirection: "column", gap: 18 }}>
          {msgs.map((m: any, k: number) => {
            const at = s.beats[`msg${k}`];
            const typing = m.who === "bot" && f >= s.beats[`typing${k}`] && f < at;
            if (typing)
              return (
                <div key={k} style={{ alignSelf: "flex-start", padding: "22px 26px", borderRadius: "6px 24px 24px 24px", background: th.dark ? th.line : "#efede8", display: "flex", gap: 9 }}>
                  {[0, 1, 2].map((i) => {
                    const y = Math.max(0, Math.sin(((f - at) / 30) * Math.PI * 4 - i * 0.9));
                    return <div key={i} style={{ width: 13, height: 13, borderRadius: 9, background: th.muted, opacity: 0.4 + 0.6 * y, transform: `translateY(${-y * 7}px)` }} />;
                  })}
                </div>
              );
            if (f < at) return null;
            const p = pop(f, at, 15, 0.7);
            const me = m.who === "user";
            const bad = m.bad && f >= vb;
            return (
              <div key={k} style={{ alignSelf: me ? "flex-end" : "flex-start", maxWidth: 680, padding: "18px 24px", borderRadius: me ? "24px 6px 24px 24px" : "6px 24px 24px 24px", background: me ? th.accent : th.dark ? th.line : "#efede8", color: me ? "#fff" : th.ink, fontFamily: PF.sans, fontWeight: 500, fontSize: 34, lineHeight: 1.25, letterSpacing: "-0.015em", opacity: tween(f, at, at + 3, 0, 1), transform: `translateY(${(1 - p) * 24}px) scale(${0.93 + p * 0.07})`, transformOrigin: me ? "100% 100%" : "0 100%", outline: bad ? "4px solid #d64040" : undefined, outlineOffset: 4 }}>
                {m.text}
              </div>
            );
          })}
        </div>
        {f >= vb ? (
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 46, display: "flex", justifyContent: "center" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "16px 26px", borderRadius: 18, border: `5px solid ${verdict.ok ? th.accent : "#d64040"}`, color: verdict.ok ? th.accent : "#d64040", background: th.card, fontFamily: PF.sans, fontWeight: 800, fontSize: 34, letterSpacing: "-0.01em", ...stamp(f, vb) }}>
              <Ico name={verdict.ok ? "check" : "x"} size={40} color={verdict.ok ? th.accent : "#d64040"} w={3} />
              {verdict.text}
            </div>
          </div>
        ) : null}
      </Card>
    </AbsoluteFill>
  );
};

/** HANDOFF: user asks for a person, the switch flips from AI to Human, a person answers */
export const Handoff: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { ask, toggle, human } = s.beats;
  const tg = tween(f, toggle, toggle + 10, 0, 1, ease.inOut);
  const pa = pop(f, ask, 15, 0.7), ph = pop(f, human, 15, 0.7);
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 150 }}>
        <Tag text={s.props.tag} th={th} f={f} />
        <div style={{ marginTop: 24 }}>
          <RiseWords text={s.props.title} f={f} at={3} th={th} size={74} />
        </div>
        <div style={{ marginTop: 18, fontFamily: PF.sans, fontWeight: 500, fontSize: 30, color: th.muted, ...fade(f, 14) }}>{s.props.sub}</div>
      </div>
      <div style={{ ...W, top: 560, display: "flex", flexDirection: "column", gap: 26 }}>
        {f >= ask ? (
          <div style={{ alignSelf: "flex-end", padding: "20px 28px", borderRadius: "26px 6px 26px 26px", background: th.accent, color: "#fff", fontFamily: PF.sans, fontWeight: 600, fontSize: 38, transform: `translateY(${(1 - pa) * 30}px) scale(${0.92 + pa * 0.08})`, transformOrigin: "100% 100%" }}>
            Quero falar com uma pessoa.
          </div>
        ) : null}
        <Card th={th} style={{ alignSelf: "center", padding: "26px 34px", display: "flex", alignItems: "center", gap: 28, ...fade(f, ask + 6, 20, 10) }}>
          <span style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 32, color: tg < 0.5 ? th.accent : th.muted }}>IA</span>
          <div style={{ position: "relative", width: 150, height: 78, borderRadius: 99, background: tg > 0.5 ? th.ink : th.accent }}>
            <div style={{ position: "absolute", top: 8, left: 8 + tg * 72, width: 62, height: 62, borderRadius: 99, background: th.card, display: "grid", placeItems: "center" }}>
              <Ico name={tg > 0.5 ? "user" : "bot"} size={34} color={tg > 0.5 ? th.ink : th.accent} w={2.2} />
            </div>
          </div>
          <span style={{ fontFamily: PF.sans, fontWeight: 700, fontSize: 32, color: tg > 0.5 ? th.ink : th.muted }}>Humano</span>
        </Card>
        {f >= human ? (
          <div style={{ alignSelf: "flex-start", display: "flex", alignItems: "flex-end", gap: 16, transform: `translateY(${(1 - ph) * 30}px)`, opacity: tween(f, human, human + 4, 0, 1) }}>
            <div style={{ width: 64, height: 64, borderRadius: 99, background: th.ink, display: "grid", placeItems: "center" }}>
              <Ico name="user" size={36} color={th.card} w={2} />
            </div>
            <div style={{ padding: "20px 28px", borderRadius: "6px 26px 26px 26px", background: th.dark ? th.line : "#efede8", color: th.ink, fontFamily: PF.sans, fontWeight: 500, fontSize: 36 }}>
              Oi! Aqui é a Ana, da recepção. 👋
            </div>
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** QUOTE: editorial statement; words light up along with the narration */
export const Quote: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const L = s.lines[0];
  const tokens = tokenize(s.props.text);
  const span = L.dur * 0.75;
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 300 }}>
        <div style={{ fontFamily: PF.serif, fontStyle: "italic", fontSize: 220, lineHeight: 0.6, color: th.accent, opacity: tween(f, 0, 12, 0, 0.9) }}>“</div>
        <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 700, fontSize: 28, letterSpacing: "0.08em", textTransform: "uppercase", color: th.muted, ...fade(f, 2) }}>{s.props.eyebrow}</div>
        <div style={{ marginTop: 28, fontFamily: PF.sans, fontWeight: 800, fontSize: 84, lineHeight: 1.04, letterSpacing: "-0.045em" }}>
          {tokens.map((t, i) => {
            const at = L.at + (span * i) / tokens.length;
            const on = tween(f, at - 4, at + 6, 0, 1);
            return (
              <span key={i} style={{ display: "inline-block", marginRight: "0.24em", color: t.acc ? th.accent : th.ink, opacity: 0.18 + 0.82 * on, transform: `translateY(${(1 - on) * 10}px)`, ...(t.acc ? { fontFamily: PF.serif, fontStyle: "italic", fontWeight: 400, fontSize: "1.12em", letterSpacing: "-0.01em" } : {}) }}>
                {t.w}
                {t.tail ? <span style={{ fontFamily: PF.sans, fontStyle: "normal", fontWeight: 800, fontSize: "0.893em", color: th.ink }}>{t.tail}</span> : null}
              </span>
            );
          })}
        </div>
        <div style={{ marginTop: 44, display: "flex", alignItems: "center", gap: 18, fontFamily: PF.sans, fontWeight: 600, fontSize: 30, color: th.muted, ...fade(f, L.at + span) }}>
          <div style={{ width: 56, height: 3, background: th.accent }} />
          {s.props.foot}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** CTA: the question, a checklist ticking off, signature card and a comment bubble */
export const Cta: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { checks, question, en } = s.props;
  const card = pop(f, s.beats.card, 16, 0.8);
  const cm = pop(f, s.beats.comment, 14, 0.7);
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: checks.length ? 170 : 300 }}>
        <RiseWords text={question} f={f} at={s.beats.q - 4} th={th} size={86} />
        <div style={{ marginTop: 20, fontFamily: PF.sans, fontWeight: 500, fontSize: 32, color: th.muted, ...fade(f, s.beats.q + 10) }}>{en}</div>
      </div>
      {checks.length ? (
        <div style={{ ...W, top: 520, display: "flex", flexDirection: "column", gap: 18 }}>
          {checks.map((c: string, k: number) => {
            const at = s.beats[`check${k}`];
            const on = tween(f, at, at + 8, 0, 1);
            return (
              <div key={c} style={{ display: "flex", alignItems: "center", gap: 22, fontFamily: PF.sans, fontWeight: 700, fontSize: 42, letterSpacing: "-0.025em", color: th.ink, ...fade(f, at - 6, 20, 10) }}>
                <div style={{ width: 62, height: 62, borderRadius: 18, border: `3px solid ${th.accent}`, background: on > 0.5 ? th.accent : "transparent", display: "grid", placeItems: "center" }}>
                  <Ico name="check" p={on} size={38} color={th.card} w={3.2} />
                </div>
                {c}
              </div>
            );
          })}
        </div>
      ) : null}
      <Card th={th} style={{ position: "absolute", left: 72, right: 72, top: checks.length ? 830 : 700, padding: "28px 34px", display: "flex", alignItems: "center", gap: 26, opacity: tween(f, s.beats.card, s.beats.card + 5, 0, 1), transform: `translateY(${(1 - card) * 40}px)` }}>
        <div style={{ flex: "none", width: 96, height: 96, borderRadius: 99, background: th.accent, color: "#fff", display: "grid", placeItems: "center", fontFamily: PF.sans, fontWeight: 800, fontSize: 38 }}>KP</div>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 42, letterSpacing: "-0.03em", color: th.ink }}>Kaique Pires</div>
          <div style={{ marginTop: 4, fontFamily: PF.sans, fontWeight: 500, fontSize: 27, lineHeight: 1.25, color: th.muted }}>Desenvolvedor e orquestrador de inteligência artificial</div>
          <div style={{ marginTop: 14, display: "flex", gap: 12 }}>
            {["💬 Comente", "🔖 Salve"].map((t) => (
              <span key={t} style={{ padding: "10px 18px", borderRadius: 999, background: th.accentSoft, color: th.accent, fontFamily: PF.sans, fontWeight: 700, fontSize: 24 }}>{t}</span>
            ))}
          </div>
        </div>
      </Card>
      {s.props.reply && f >= s.beats.comment ? (
        <div style={{ position: "absolute", right: 90, top: checks.length ? 1040 : 900, padding: "16px 24px", borderRadius: "24px 24px 6px 24px", background: th.ink, color: th.bg, fontFamily: PF.sans, fontWeight: 600, fontSize: 30, transform: `scale(${cm}) rotate(${(1 - cm) * 6}deg)`, transformOrigin: "100% 100%" }}>
          {s.props.reply}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const SCENES_A = { hook: Hook, contrast: Contrast, chat: Chat, handoff: Handoff, quote: Quote, cta: Cta };
