import { Img, staticFile } from "remotion";
import { blurIn } from "./anim";
import { C, F } from "./theme";

export const Kicker: React.FC<{ f: number; at?: number; color?: string; children: React.ReactNode }> = ({ f, at = 0, color = C.green, children }) => {
  const s = blurIn(f, at, 6, 8);
  return (
    <div
      style={{
        ...s,
        display: "inline-flex",
        alignItems: "center",
        gap: 12,
        padding: "12px 22px",
        borderRadius: 999,
        border: `1px solid ${color}77`,
        background: `${color}14`,
        color,
        fontFamily: F.mono,
        fontSize: 28,
        letterSpacing: "0.12em",
        lineHeight: 1,
      }}
    >
      <span style={{ width: 10, height: 10, borderRadius: 99, background: color, boxShadow: `0 0 12px ${color}` }} />
      {children}
    </div>
  );
};

/** Per-word blur reveal. words: [text, color?] */
export const Words: React.FC<{ f: number; at: number; words: [string, string?][]; size: number; gap?: number; stagger?: number; style?: React.CSSProperties; font?: string }> = ({
  f,
  at,
  words,
  size,
  stagger = 3,
  style,
  font = F.display,
}) => (
  <div style={{ fontFamily: font, fontWeight: 900, fontSize: size, lineHeight: 1.06, color: C.text, letterSpacing: "-0.01em", ...style }}>
    {words.map(([w, col], i) =>
      w === "\n" ? (
        <br key={i} />
      ) : (
        <span
          key={i}
          style={{
            display: "inline-block",
            marginRight: "0.26em",
            color: col ?? C.text,
            textShadow: col ? `0 0 28px ${col}88` : undefined,
            ...blurIn(f, at + i * stagger, 5, 12),
          }}
        >
          {w}
        </span>
      ),
    )}
  </div>
);

export const Icon: React.FC<{ name: string; size: number; color: string }> = ({ name, size, color }) => (
  <div
    style={{
      width: size,
      height: size,
      backgroundColor: color,
      WebkitMaskImage: `url(${staticFile(name)})`,
      maskImage: `url(${staticFile(name)})`,
      WebkitMaskSize: "contain",
      maskSize: "contain",
      WebkitMaskRepeat: "no-repeat",
      maskRepeat: "no-repeat",
      WebkitMaskPosition: "center",
    }}
  />
);

/** Hidden preloader so mask icons are fetched before frames render */
export const Preload: React.FC<{ files: string[] }> = ({ files }) => (
  <div style={{ position: "absolute", width: 1, height: 1, opacity: 0, overflow: "hidden" }}>
    {files.map((x) => (
      <Img key={x} src={staticFile(x)} style={{ width: 1, height: 1 }} />
    ))}
  </div>
);
