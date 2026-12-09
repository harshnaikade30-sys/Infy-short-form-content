import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, useCurrentFrame, Easing } from "remotion";
import { brand, fmt, ms, EASE_OUT } from "./theme";
import { PopIn } from "./PopIn";

/** Key 5 — full-screen text. One idea, high contrast, nothing else on screen. */
export const FullScreenText: React.FC<{
  text: string; accent?: string; invert?: boolean;
}> = ({ text, accent, invert = false }) => {
  const background = invert ? brand.color.neutralRamp[10] : brand.color.surface.base;
  const colour = invert ? brand.color.text.onDark : brand.color.text.primary;

  return (
    <AbsoluteFill
      style={{
        background, alignItems: "center", justifyContent: "center",
        padding: `0 ${fmt.width * fmt.safe.x}px`,
      }}
    >
      <PopIn>
        <div
          style={{
            fontFamily: brand.type.families.display,
            fontWeight: brand.type.weights.black,
            fontSize: fmt.fullScreenSize,
            lineHeight: 1.08,
            letterSpacing: "-0.03em",
            color: colour,
            textAlign: "center",
            maxWidth: fmt.width * 0.86,
          }}
        >
          {accent ? (
            <>
              {text.split(accent)[0]}
              <span style={{ color: brand.color.primary }}>{accent}</span>
              {text.split(accent).slice(1).join(accent)}
            </>
          ) : (
            text
          )}
        </div>
      </PopIn>
    </AbsoluteFill>
  );
};

/** Key 5 — single-element scene: one screen recording or image filling the frame. */
export const SingleElement: React.FC<{
  src: string; kind?: "image" | "video"; label?: string;
}> = ({ src, kind = "image", label }) => (
  <AbsoluteFill style={{ background: brand.color.neutralRamp[11] }}>
    <PopIn style={{ width: "100%", height: "100%" }}>
      <div
        style={{
          width: "100%", height: "100%", display: "grid", placeItems: "center",
          padding: fmt.width * 0.05,
        }}
      >
        <div
          style={{
            width: "100%", borderRadius: brand.shape.radius, overflow: "hidden",
            border: `${brand.shape.strokeWidth}px solid rgba(255,255,255,0.16)`,
          }}
        >
          {kind === "video" ? (
            <OffthreadVideo src={src} style={{ width: "100%", display: "block" }} />
          ) : (
            <Img src={src} style={{ width: "100%", display: "block" }} />
          )}
        </div>
      </div>
    </PopIn>
    {label ? (
      <div
        style={{
          position: "absolute", left: 0, right: 0,
          bottom: fmt.height * fmt.safe.bottom * 0.5,
          textAlign: "center",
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

/**
 * Key 5 — out-of-frame zoom. Pulls back from the A-roll to reveal a wider canvas.
 * Expensive; at most twice per video.
 */
export const OutOfFrameZoom: React.FC<{
  children: React.ReactNode; fromScale?: number; toScale?: number; durationMs?: number;
}> = ({ children, fromScale = 1, toScale = 0.52, durationMs = 900 }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, ms(durationMs)], [fromScale, toScale], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(...EASE_OUT),
  });
  return (
    <AbsoluteFill style={{ background: brand.color.neutralRamp[11] }}>
      <AbsoluteFill style={{ transform: `scale(${scale})` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
