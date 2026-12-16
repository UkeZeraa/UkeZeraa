import { AbsoluteFill, useCurrentFrame } from "remotion";
import { tween } from "./anim";
import { C } from "./theme";

/** Persistent synthwave world: it never cuts, scenes transition over it. */
export const Background: React.FC = () => {
  const f = useCurrentFrame();
  const reveal = tween(f, 4, 40, 0, 1); // grid + horizon fade in after the hook's dot
  const scroll = (f * 2.2) % 80;
  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      {/* same gradients as the HyperFrames hook so the seam is invisible */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(900px 700px at 80% -5%, #3a1160 0%, rgba(58,17,96,0) 60%), radial-gradient(700px 600px at 0% 110%, #1b0a3a 0%, rgba(27,10,58,0) 70%)",
        }}
      />
      {/* horizon glow */}
      <AbsoluteFill
        style={{
          opacity: reveal,
          background: `linear-gradient(180deg, rgba(0,0,0,0) 62%, ${C.horizon} 74%, rgba(255,43,214,0.18) 76%, rgba(0,0,0,0) 77%)`,
        }}
      />
      {/* perspective grid floor */}
      <div
        style={{
          position: "absolute",
          left: -600,
          right: -600,
          top: 1010,
          height: 900,
          transformOrigin: "50% 0%",
          transform: "perspective(500px) rotateX(62deg)",
          opacity: reveal * 0.55,
          backgroundImage: `linear-gradient(${C.magenta}55 2px, transparent 2px), linear-gradient(90deg, ${C.magenta}40 2px, transparent 2px)`,
          backgroundSize: "80px 80px",
          backgroundPosition: `0px ${scroll}px`,
          maskImage: "linear-gradient(180deg, rgba(0,0,0,0.2), #000 40%)",
          WebkitMaskImage: "linear-gradient(180deg, rgba(0,0,0,0.2), #000 40%)",
        }}
      />
      {/* fine top grid, like the hook */}
      <AbsoluteFill
        style={{
          opacity: reveal * 0.8,
          backgroundImage:
            "linear-gradient(rgba(139,92,246,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(139,92,246,0.08) 1px, transparent 1px)",
          backgroundSize: "60px 60px",
          backgroundPosition: `0px ${(f * 0.6) % 60}px`,
          maskImage: "linear-gradient(180deg, #000 0%, rgba(0,0,0,0) 70%)",
          WebkitMaskImage: "linear-gradient(180deg, #000 0%, rgba(0,0,0,0) 70%)",
        }}
      />
      {/* vignette */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};
