import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// "Pro" look: editorial, light, one accent. No glow, no neon.
export const P = {
  paper: "#f4f2ee",
  card: "#ffffff",
  ink: "#111113",
  ink2: "#5b5b62",
  ink3: "#8d8b93",
  line: "#e2dfd8",
  green: "#0e8f4e",
  greenSoft: "#e3f1e8",
  greenText: "#d7efe0",
  loss: "#c2410c",
  waWall: "#efeae2",
  waOut: "#d9fdd3",
  tick: "#53bdeb",
};

export const PF = {
  sans: "Inter, sans-serif",
  serif: "'Instrument Serif', serif",
};

export const shadow = "0 1px 2px rgba(17,17,19,0.04), 0 14px 34px rgba(17,17,19,0.07)";

[400, 500, 600, 700, 800].forEach((w) =>
  loadFont({ family: "Inter", url: staticFile(`fonts-pro/inter-latin-${w}-normal.woff2`), weight: String(w) }),
);
loadFont({ family: "Instrument Serif", url: staticFile("fonts-pro/instrument-serif-latin-400-italic.woff2"), weight: "400", style: "italic" });
