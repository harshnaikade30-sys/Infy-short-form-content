import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, Easing } from "remotion";
import { brand, fmt, ms, EASE_OUT } from "./theme";

/**
 * Key 3 — circular counter. The number animates to its value; it never cuts to it.
 */
export const Counter: React.FC<{
  value: number; suffix?: string; label?: string;
  durationMs?: number; size?: number; maxValue?: number;
}> = ({ value, suffix = "", label, durationMs = 1400, size = 420, maxValue }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [ms(150), ms(150 + durationMs)], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(...EASE_OUT),
  });

  const ceiling = maxValue ?? (suffix === "%" ? 100 : value);
  const shown = Math.round(value * progress);
  const stroke = 18;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const filled = circumference * (progress * (value / (ceiling || value || 1)));

  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 28 }}>
      <div style={{ position: "relative", width: size, height: size }}>
        <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
          <circle
            cx={size / 2} cy={size / 2} r={radius} fill="none"
            stroke={brand.color.neutralRamp[4]} strokeWidth={stroke} opacity={0.35}
          />
          <circle
            cx={size / 2} cy={size / 2} r={radius} fill="none"
            stroke={brand.color.primary} strokeWidth={stroke} strokeLinecap="round"
            strokeDasharray={`${filled} ${circumference}`}
          />
        </svg>
        <div
          style={{
            position: "absolute", inset: 0, display: "grid", placeItems: "center",
            fontFamily: brand.type.families.display,
            fontWeight: brand.type.weights.black,
            fontSize: size * 0.26,
            color: brand.color.text.onDark,
            fontVariantNumeric: "tabular-nums",
          }}
        >
          {shown}{suffix}
        </div>
      </div>
      {label ? (
        <div
          style={{
            fontFamily: brand.type.families.body,
            fontWeight: brand.type.weights.medium,
            fontSize: fmt.captionSize * 0.5,
            color: "rgba(255,255,255,0.72)",
          }}
        >
          {label}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
