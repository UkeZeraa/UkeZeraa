import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

export const W = 1080;
export const H = 1350;
export const FPS = 30;

// Tokens from DESIGN.md (Synthwave Command Deck)
export const C = {
  ink: "#0b0518",
  horizon: "#2a0b46",
  panel: "#120a24",
  raised: "#180e30",
  hair: "#2a1d4a",
  hairStrong: "#3b2a66",
  text: "#f1ecff",
  soft: "#c2b6e3",
  muted: "#9a8cc4",
  cyan: "#00f0ff",
  magenta: "#ff2bd6",
  violet: "#8b5cf6",
  violetText: "#a78bfa",
  green: "#39ff88",
  red: "#ff4d6d",
  yellow: "#ffd36b",
};

export const F = {
  display: "Orbitron, sans-serif",
  body: "Rajdhani, sans-serif",
  mono: "'Share Tech Mono', monospace",
};

const fonts: [string, string, string][] = [
  ["Orbitron", "fonts/orbitron-latin.woff2", "400 900"],
  ["Rajdhani", "fonts/rajdhani-500-latin.woff2", "500"],
  ["Rajdhani", "fonts/rajdhani-700-latin.woff2", "700"],
  ["Share Tech Mono", "fonts/share-tech-mono-400-latin.woff2", "400"],
];
fonts.forEach(([family, file, weight]) => {
  loadFont({ family, url: staticFile(file), weight });
});
