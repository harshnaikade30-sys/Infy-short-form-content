import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Rect } from "./Camera";
import { window_, EASE, anim } from "./motion";

export type HighlightMode = "outline" | "tint" | "dim";

/**
 * Showing which region is interactive, without making its text unreadable.
 *
 * A flat colour wash over a card is the obvious thing and the wrong one: it
 * drops the contrast of everything underneath at exactly the moment the
 * viewer is being asked to read it.
 *
 *  - `outline` (default) adds a ring and leaves the content untouched
 *  - `tint` washes at low alpha and sits BEHIND the content
 *  - `dim` darkens everything outside the rect, which is the strongest way to
 *    direct the eye and costs the target nothing
 */
export const Highlight: React.FC<{
  rect: Rect;
  inAt: number;
  outAt: number;
  mode?: HighlightMode;
  color?: string;
  radius?: number;
  /** stage size, needed by `dim` */
  stage?: { w: number; h: number };
}> = ({ rect, inAt, outAt, mode = "outline", color = "#0066CC", radius = 42, stage }) => {
  const frame = useCurrentFrame();
  const p = window_(frame, inAt, outAt, 320, 280);
  if (p <= 0.001) return null;

  if (mode === "dim") {
    if (!stage) return null;
    return (
      <AbsoluteFill style={{ pointerEvents: "none" }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "rgba(10,16,24,0.52)",
            opacity: p,
            // A hole over the target: everything else darkens, the target
            // keeps its own contrast exactly as designed.
            WebkitMaskImage: `radial-gradient(circle at 0 0, #000 0, #000 0)`,
            clipPath: `polygon(0 0, 100% 0, 100% 100%, 0 100%, 0 ${rect.y}px, ${rect.x}px ${rect.y}px, ${rect.x}px ${rect.y + rect.h}px, ${rect.x + rect.w}px ${rect.y + rect.h}px, ${rect.x + rect.w}px ${rect.y}px, 0 ${rect.y}px)`,
          }}
        />
      </AbsoluteFill>
    );
  }

  const grow = anim(frame, { at: inAt, dur: 320, ease: EASE.out });
  return (
    <div
      style={{
        position: "absolute",
        left: rect.x,
        top: rect.y,
        width: rect.w,
        height: rect.h,
        borderRadius: radius,
        opacity: p,
        pointerEvents: "none",
        // Behind the content for a tint; the outline needs no stacking help.
        zIndex: mode === "tint" ? 0 : 3,
        background: mode === "tint" ? `color-mix(in srgb, ${color} 9%, transparent)` : "transparent",
        boxShadow:
          mode === "outline"
            ? `0 0 0 ${(3 * grow).toFixed(2)}px color-mix(in srgb, ${color} 85%, transparent), 0 0 0 ${(10 * grow).toFixed(2)}px color-mix(in srgb, ${color} 14%, transparent)`
            : "none",
      }}
    />
  );
};
