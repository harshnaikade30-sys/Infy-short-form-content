import React from "react";
import { AbsoluteFill } from "remotion";
import { brand, fmt } from "./theme";
import { PopIn } from "./PopIn";

const Rhombus: React.FC<{ n: number; size?: number }> = ({ n, size = 120 }) => (
  <div style={{ position: "relative", width: size, height: size }}>
    <div
      style={{
        position: "absolute", inset: 0, transform: "rotate(45deg)",
        borderRadius: brand.shape.radiusSm,
        background: `linear-gradient(180deg, ${brand.color.blueRamp[5]} 0%, ${brand.color.primary} 100%)`,
        border: `${brand.shape.strokeWidth}px solid ${brand.color.blueRamp[3]}`,
      }}
    />
    <div
      style={{
        position: "absolute", inset: 0, display: "grid", placeItems: "center",
        fontFamily: brand.type.families.display,
        fontWeight: brand.type.weights.black,
        fontSize: size * 0.42, color: brand.color.text.onDark,
      }}
    >
      {n}
    </div>
  </div>
);

/** Key 2 — introduce all chapters once, staggered 120ms apart. */
export const ListicleIntro: React.FC<{ count: number; size?: number }> = ({ count, size }) => (
  <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 48 }}>
    <div style={{ display: "flex", gap: 56 }}>
      {Array.from({ length: count }, (_, i) => (
        <PopIn key={i} delayMs={i * 120}>
          <Rhombus n={i + 1} size={size} />
        </PopIn>
      ))}
    </div>
  </AbsoluteFill>
);

/** Key 2 — recall a single chapter with its title sliding in from the left. */
export const ChapterRecall: React.FC<{ n: number; title: string; size?: number }> = ({
  n, title, size,
}) => (
  <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
      <PopIn>
        <Rhombus n={n} size={size} />
      </PopIn>
      <PopIn delayMs={140}>
        <div
          style={{
            fontFamily: brand.type.families.display,
            fontWeight: brand.type.weights.bold,
            fontSize: fmt.captionSize * 1.15,
            color: brand.color.text.onDark,
            letterSpacing: "-0.02em",
            maxWidth: fmt.width * 0.5,
          }}
        >
          {title}
        </div>
      </PopIn>
    </div>
  </AbsoluteFill>
);
