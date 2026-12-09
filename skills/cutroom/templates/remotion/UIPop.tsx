import React from "react";
import { AbsoluteFill, Img, interpolate, useCurrentFrame, Easing } from "remotion";
import { brand, fmt, ms, EASE_OUT } from "./theme";
import { PopIn } from "./PopIn";

/** Key 3 — notification pop. Slides down from the top edge, rests, slides back. */
export const NotificationPop: React.FC<{
  title: string; body?: string; logoSrc?: string; holdMs?: number;
}> = ({ title, body, logoSrc, holdMs = 2200 }) => {
  const frame = useCurrentFrame();
  const inEnd = ms(brand.motion.slide.durationMs);
  const outStart = ms(holdMs);

  const y = interpolate(
    frame,
    [0, inEnd, outStart, outStart + inEnd],
    [-160, 0, 0, -160],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(...EASE_OUT) },
  );

  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: fmt.height * fmt.safe.top }}>
      <div
        style={{
          transform: `translateY(${y}px)`,
          display: "flex", alignItems: "center", gap: 22,
          padding: "24px 32px", minWidth: fmt.width * 0.62,
          borderRadius: brand.shape.radius,
          background: "rgba(255,255,255,0.14)",
          border: `${brand.shape.strokeWidth}px solid rgba(255,255,255,0.22)`,
          backdropFilter: "blur(24px)",
        }}
      >
        {logoSrc ? (
          <Img src={logoSrc} style={{ width: 64, height: 64, borderRadius: brand.shape.radiusSm }} />
        ) : null}
        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <div
            style={{
              fontFamily: brand.type.families.display,
              fontWeight: brand.type.weights.bold,
              fontSize: fmt.captionSize * 0.62,
              color: brand.color.text.onDark,
            }}
          >
            {title}
          </div>
          {body ? (
            <div
              style={{
                fontFamily: brand.type.families.body,
                fontWeight: brand.type.weights.regular,
                fontSize: fmt.captionSize * 0.46,
                color: "rgba(255,255,255,0.78)",
              }}
            >
              {body}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Key 3 — before / after. Two equal cards, one thin arrow. Never a third element. */
export const BeforeAfter: React.FC<{
  before: React.ReactNode; after: React.ReactNode;
  beforeLabel?: string; afterLabel?: string;
}> = ({ before, after, beforeLabel, afterLabel }) => {
  const card: React.CSSProperties = {
    flex: 1, aspectRatio: "1 / 1", display: "grid", placeItems: "center",
    borderRadius: brand.shape.radius,
    background: "rgba(255,255,255,0.1)",
    border: `${brand.shape.strokeWidth}px solid rgba(255,255,255,0.2)`,
    backdropFilter: "blur(18px)",
  };
  const label: React.CSSProperties = {
    fontFamily: brand.type.families.body,
    fontWeight: brand.type.weights.medium,
    fontSize: fmt.captionSize * 0.42,
    color: brand.color.text.tertiary,
    textAlign: "center", marginTop: 14,
  };

  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          display: "flex", alignItems: "center", gap: 28,
          width: fmt.width * (1 - fmt.safe.x * 2),
        }}
      >
        <PopIn style={{ flex: 1 }}>
          <div style={card}>{before}</div>
          {beforeLabel ? <div style={label}>{beforeLabel}</div> : null}
        </PopIn>
        <PopIn delayMs={160}>
          <svg width="56" height="24" viewBox="0 0 56 24" fill="none">
            <path
              d="M2 12h48m0 0l-9-8m9 8l-9 8"
              stroke={brand.color.text.tertiary}
              strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
            />
          </svg>
        </PopIn>
        <PopIn delayMs={300} style={{ flex: 1 }}>
          <div style={card}>{after}</div>
          {afterLabel ? <div style={label}>{afterLabel}</div> : null}
        </PopIn>
      </div>
    </AbsoluteFill>
  );
};

/** Key 3 — list pop. Blurred card, items revealed 140ms apart, max 5. */
export const ListPop: React.FC<{ items: string[] }> = ({ items }) => (
  <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
    <PopIn>
      <div
        style={{
          display: "flex", flexDirection: "column", gap: 20,
          padding: 40, minWidth: fmt.width * 0.66,
          borderRadius: brand.shape.radius,
          background: "rgba(255,255,255,0.1)",
          border: `${brand.shape.strokeWidth}px solid rgba(255,255,255,0.2)`,
          backdropFilter: "blur(22px)",
        }}
      >
        {items.slice(0, 5).map((item, i) => (
          <PopIn key={i} delayMs={200 + i * 140}>
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
              <div
                style={{
                  width: 12, height: 12, borderRadius: 999,
                  background: brand.color.primary, flexShrink: 0,
                }}
              />
              <div
                style={{
                  fontFamily: brand.type.families.body,
                  fontWeight: brand.type.weights.semibold,
                  fontSize: fmt.captionSize * 0.56,
                  color: brand.color.text.onDark,
                }}
              >
                {item}
              </div>
            </div>
          </PopIn>
        ))}
      </div>
    </PopIn>
  </AbsoluteFill>
);
