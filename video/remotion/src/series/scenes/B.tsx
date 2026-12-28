import { AbsoluteFill, interpolate } from "remotion";
import { Card, clamp, ease, fade, Ico, PF, pop, Rich, RiseWords, SP, stamp, Tag, tween, useF } from "../kit";

const W = { position: "absolute" as const, left: 72, right: 72 };

/** COMPARE: two columns arrive with their lines, a VS badge slams in between */
export const Compare: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { a, b, title } = s.props;
  const col = (x: any, at: number, hi: boolean) => {
    const p = pop(f, at, 15, 0.8);
    return (
      <Card th={th} style={{ flex: 1, padding: "36px 32px", minHeight: 520, display: "flex", flexDirection: "column", gap: 22, opacity: tween(f, at, at + 5, 0, 1), transform: `translateY(${(1 - p) * 70}px) rotate(${(1 - p) * (hi ? 3 : -3)}deg)`, border: hi ? `2px solid ${th.accent}` : `1px solid ${th.line}` }}>
        <div style={{ width: 110, height: 110, borderRadius: 30, background: hi ? th.accent : th.accentSoft, display: "grid", placeItems: "center" }}>
          <Ico name={x.icon} p={tween(f, at + 2, at + 20, 0, 1)} size={62} color={hi ? "#fff" : th.accent} w={1.7} />
        </div>
        <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 30, letterSpacing: "0.06em", textTransform: "uppercase", color: hi ? th.accent : th.muted }}>{x.label}</div>
        <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 50, lineHeight: 1.04, letterSpacing: "-0.04em", color: th.ink }}>{x.head}</div>
        <div style={{ fontFamily: PF.sans, fontWeight: 500, fontSize: 32, lineHeight: 1.25, color: th.muted }}>{x.sub}</div>
      </Card>
    );
  };
  const vs = s.beats.vs;
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 160 }}>
        <RiseWords text={title} f={f} at={3} th={th} size={82} />
      </div>
      <div style={{ ...W, top: 380, display: "flex", gap: 28 }}>
        {col(a, s.beats.a, false)}
        {col(b, s.beats.b, true)}
      </div>
      {f >= vs ? (
        <div style={{ position: "absolute", left: 540 - 56, top: 324, width: 112, height: 112, borderRadius: 99, background: th.ink, color: th.bg, display: "grid", placeItems: "center", fontFamily: PF.sans, fontWeight: 800, fontSize: 40, zIndex: 3, ...stamp(f, vs) }}>VS</div>
      ) : null}
    </AbsoluteFill>
  );
};

/** DOCSWAP: the knowledge doc gets the new price; the AI answers with it, no retraining */
export const DocSwap: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { strike, new: nw, answer, done } = s.beats;
  const sp = tween(f, strike, strike + 8, 0, 1);
  const typedN = Math.round(interpolate(f, [nw, nw + 14], [0, s.props.new.length], clamp));
  const pa = pop(f, answer, 15, 0.7);
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 160 }}>
        <RiseWords text={s.props.title} f={f} at={3} th={th} size={92} />
      </div>
      <Card th={th} style={{ position: "absolute", left: 72, width: 560, top: 360, padding: "34px 36px", ...fade(f, 4, 40, 14) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, fontFamily: PF.sans, fontWeight: 700, fontSize: 26, letterSpacing: "0.06em", textTransform: "uppercase", color: th.muted }}>
          <Ico name="doc" size={34} color={th.accent} w={2} /> base-de-conhecimento.md
        </div>
        {[0.9, 0.7, 0.8].map((w, i) => (
          <div key={i} style={{ marginTop: 18, height: 14, width: `${w * 100}%`, borderRadius: 8, background: th.line }} />
        ))}
        <div style={{ marginTop: 28, position: "relative", fontFamily: PF.sans, fontWeight: 700, fontSize: 38, color: th.muted, width: "fit-content" }}>
          {s.props.old}
          <div style={{ position: "absolute", left: -4, right: -4, top: "52%", height: 5, background: "#d64040", transform: `scaleX(${sp})`, transformOrigin: "0 50%" }} />
        </div>
        <div style={{ marginTop: 12, fontFamily: PF.sans, fontWeight: 800, fontSize: 42, color: th.accent, minHeight: 52 }}>
          {s.props.new.slice(0, typedN)}
          {f >= nw && typedN < s.props.new.length ? <span style={{ opacity: Math.floor(f / 3) % 2 }}>|</span> : null}
        </div>
      </Card>
      {f >= answer ? (
        <div style={{ position: "absolute", right: 72, top: 700, width: 600, display: "flex", gap: 16, alignItems: "flex-end", transform: `translateY(${(1 - pa) * 30}px)`, opacity: tween(f, answer, answer + 4, 0, 1) }}>
          <div style={{ flex: "none", width: 72, height: 72, borderRadius: 99, background: th.accent, display: "grid", placeItems: "center" }}>
            <Ico name="bot" size={40} color="#fff" w={2} />
          </div>
          <div style={{ padding: "22px 26px", borderRadius: "6px 26px 26px 26px", background: th.card, border: `1px solid ${th.line}`, fontFamily: PF.sans, fontWeight: 500, fontSize: 34, lineHeight: 1.25, color: th.ink }}>
            O Plano Pro agora custa <b style={{ color: th.accent }}>R$ 249</b>.
          </div>
        </div>
      ) : null}
      {f >= done ? (
        <div style={{ position: "absolute", left: 72, top: 940, display: "flex", alignItems: "center", gap: 16, padding: "18px 28px", borderRadius: 999, background: th.accent, color: "#fff", fontFamily: PF.sans, fontWeight: 800, fontSize: 36, ...fade(f, done, 20, 10) }}>
          <Ico name="check" size={40} color="#fff" w={3} /> {s.props.done}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** RULE: a two-row table that settles the debate */
export const Rule: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 260 }}>
        <Tag text="A regra · The rule" th={th} f={f} />
      </div>
      <div style={{ ...W, top: 380, display: "flex", flexDirection: "column", gap: 26 }}>
        {s.props.rows.map((r: any, k: number) => {
          const at = s.beats[`r${k}`];
          const p = pop(f, at, 15, 0.8);
          return (
            <Card key={r.k} th={th} style={{ padding: "40px 40px", opacity: tween(f, at, at + 5, 0, 1), transform: `translateX(${(1 - p) * (k ? 120 : -120)}px)` }}>
              <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 34, letterSpacing: "0.04em", textTransform: "uppercase", color: th.accent }}>{r.k}</div>
              <div style={{ marginTop: 10, fontFamily: PF.sans, fontWeight: 800, fontSize: 64, letterSpacing: "-0.045em", lineHeight: 1.05, color: th.ink }}>
                muda <Rich text={r.v} th={th} />
              </div>
            </Card>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** STATS: three giant counters land on the beat of each spoken number */
export const Stats: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 170 }}>
        <Tag text={s.props.eyebrow} th={th} f={f} />
      </div>
      <div style={{ position: "absolute", left: 20, right: 72, top: 290, display: "flex", flexDirection: "column", gap: 14 }}>
        {s.props.items.map((it: any, k: number) => {
          const at = s.beats[`n${k}`];
          const p = pop(f, at, 12, 0.6);
          const isPlus = it.n.endsWith("+");
          const target = parseInt(it.n, 10);
          const val = Math.round(interpolate(f, [at, at + 12], [0, target], { ...clamp, easing: ease.out }));
          return (
            <div key={k} style={{ display: "flex", alignItems: "baseline", gap: 30, opacity: tween(f, at, at + 3, 0, 1), transform: `translateX(${(1 - p) * -80}px)` }}>
              <div style={{ width: 430, textAlign: "right", fontFamily: PF.sans, fontWeight: 800, fontSize: 200, lineHeight: 0.95, letterSpacing: "-0.07em", color: k === 1 ? th.accent : th.ink, fontVariantNumeric: "tabular-nums" }}>
                {val}
                {isPlus ? "+" : ""}
              </div>
              <div style={{ fontFamily: PF.serif, fontStyle: "italic", fontSize: 92, color: k === 1 ? th.accent : th.ink }}>{it.label}</div>
            </div>
          );
        })}
      </div>
      <div style={{ ...W, top: 1010, fontFamily: PF.sans, fontWeight: 500, fontSize: 32, color: th.muted, ...fade(f, s.beats.n2 + 8) }}>{s.props.sub}</div>
    </AbsoluteFill>
  );
};

/** TENANTS: three companies, each locked to its own data; a cross-access attempt is blocked */
export const Tenants: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { boxes, lock, block } = s.beats;
  const reach = tween(f, lock + 4, block, 0, 1, ease.inOut);
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 160 }}>
        <RiseWords text={s.props.title} f={f} at={3} th={th} size={78} />
      </div>
      <div style={{ ...W, top: 450, display: "flex", gap: 24 }}>
        {s.props.companies.map((c: string, k: number) => {
          const at = boxes + k * 5;
          const p = pop(f, at, 15, 0.8);
          return (
            <Card key={c} th={th} style={{ flex: 1, padding: "28px 24px", display: "flex", flexDirection: "column", alignItems: "center", gap: 18, opacity: tween(f, at, at + 5, 0, 1), transform: `translateY(${(1 - p) * 60}px)` }}>
              <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 34, letterSpacing: "-0.02em", color: th.ink }}>{c}</div>
              <Ico name="db" size={96} color={th.accent} w={1.6} p={tween(f, at + 2, at + 18, 0, 1)} />
              <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "10px 18px", borderRadius: 999, background: th.accentSoft, color: th.accent, fontFamily: PF.sans, fontWeight: 700, fontSize: 24, opacity: tween(f, lock + k * 3, lock + k * 3 + 6, 0, 1), transform: `scale(${pop(f, lock + k * 3, 10, 0.6)})` }}>
                <Ico name="lock" size={26} color={th.accent} w={2.4} /> só os dela
              </div>
            </Card>
          );
        })}
      </div>
      {/* a dashed attempt from company A to company C's data, blocked */}
      <svg style={{ position: "absolute", left: 0, top: 0 }} width="1080" height="1350">
        <path d="M 250 790 C 400 930, 700 930, 840 790" fill="none" stroke="#d64040" strokeWidth="5" strokeDasharray="14 12" pathLength={1} style={{ strokeDasharray: `${reach} 1` }} opacity={f >= lock ? 0.9 : 0} />
      </svg>
      {f >= block ? (
        <div style={{ position: "absolute", left: 540 - 60, top: 840, width: 120, height: 120, borderRadius: 99, background: "#d64040", display: "grid", placeItems: "center", ...stamp(f, block) }}>
          <Ico name="x" size={70} color="#fff" w={3.2} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** CODE: editor types the query, the tenant filter line lights up */
export const Code: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const { code, file, hl, note, title } = s.props;
  const all = code.join("\n");
  const n = Math.round(interpolate(f, [s.beats.type0, s.beats.type1], [0, all.length], clamp));
  let left = n;
  const hlOn = tween(f, s.beats.hl, s.beats.hl + 8, 0, 1);
  const kw = /\b(export|async|function|return|await|const)\b/g;
  const paint = (txt: string) => txt.split(kw).map((t, i) => (i % 2 ? <span key={i} style={{ color: "#c792ea" }}>{t}</span> : <span key={i}>{t}</span>));
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 160 }}>
        <RiseWords text={title} f={f} at={3} th={th} size={78} />
      </div>
      <div style={{ position: "absolute", left: 72, right: 72, top: 420, borderRadius: 26, background: "#17151a", boxShadow: "0 30px 60px rgba(0,0,0,0.3)", overflow: "hidden", ...fade(f, 4, 40, 14) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "16px 24px", borderBottom: "1px solid #2b2830" }}>
          {["#ff5f57", "#febc2e", "#28c840"].map((c) => <span key={c} style={{ width: 13, height: 13, borderRadius: 9, background: c }} />)}
          <span style={{ marginLeft: 12, fontFamily: "monospace", fontSize: 24, color: "#9b98a3" }}>{file}</span>
        </div>
        <div style={{ padding: "24px 28px", fontFamily: "'JetBrains Mono', 'SF Mono', Menlo, monospace", fontSize: 27, lineHeight: 1.6, color: "#ede9f3", whiteSpace: "pre", fontVariantLigatures: "none" }}>
          {code.map((ln: string, i: number) => {
            const shown = ln.slice(0, Math.max(0, left));
            left -= ln.length + 1;
            const isHl = i === hl;
            return (
              <div key={i} style={{ position: "relative", minHeight: 50 }}>
                {isHl ? <div style={{ position: "absolute", left: -28, right: -28, top: 0, bottom: 0, background: th.accent, opacity: 0.22 * hlOn }} /> : null}
                {isHl ? <div style={{ position: "absolute", left: -28, top: 0, bottom: 0, width: 6, background: th.accent, opacity: hlOn }} /> : null}
                <span style={{ position: "relative" }}>{paint(shown)}</span>
              </div>
            );
          })}
        </div>
      </div>
      {f >= s.beats.note ? (
        <div style={{ position: "absolute", left: 72, top: 900, display: "flex", alignItems: "center", gap: 14, padding: "18px 26px", borderRadius: 999, background: th.accent, color: "#fff", fontFamily: PF.sans, fontWeight: 700, fontSize: 32, ...fade(f, s.beats.note, 20, 10) }}>
          <Ico name="shield" size={36} color="#fff" w={2.2} /> {note}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** BENTO: four tiles build the product on top of the foundation */
export const Bento: React.FC<SP> = ({ s, th }) => {
  const f = useF();
  const items = s.props.items;
  return (
    <AbsoluteFill>
      <div style={{ ...W, top: 160 }}>
        <RiseWords text={s.props.title} f={f} at={3} th={th} size={84} />
      </div>
      <div style={{ ...W, top: 330, display: "grid", gridTemplateColumns: "1.2fr 1fr", gridTemplateRows: "300px 300px", gap: 22 }}>
        {items.map((it: any, k: number) => {
          const at = s.beats[`i${k}`];
          const p = pop(f, at, 15, 0.8);
          const big = k === 2;
          return (
            <Card key={it.t} th={th} style={{ padding: 32, display: "flex", flexDirection: "column", justifyContent: "space-between", background: big ? th.accent : th.card, gridColumn: k === 0 ? "1 / span 1" : undefined, opacity: tween(f, at, at + 5, 0, 1), transform: `scale(${0.85 + p * 0.15}) rotate(${(1 - p) * (k % 2 ? 4 : -4)}deg)` }}>
              <Ico name={it.icon} p={tween(f, at + 2, at + 20, 0, 1)} size={84} color={big ? "#fff" : th.accent} w={1.7} />
              <div style={{ fontFamily: PF.sans, fontWeight: 800, fontSize: 44, letterSpacing: "-0.035em", lineHeight: 1.05, color: big ? "#fff" : th.ink }}>{it.t}</div>
            </Card>
          );
        })}
      </div>
      <div style={{ ...W, top: 990, height: 14, borderRadius: 8, background: th.ink, ...fade(f, 2, 20, 10) }} />
      <div style={{ ...W, top: 1015, fontFamily: PF.sans, fontWeight: 700, fontSize: 24, letterSpacing: "0.1em", textTransform: "uppercase", color: th.muted, ...fade(f, 6) }}>Fundação: segurança multiempresa</div>
    </AbsoluteFill>
  );
};

export const SCENES_B = { compare: Compare, docswap: DocSwap, rule: Rule, stats: Stats, tenants: Tenants, code: Code, bento: Bento };
