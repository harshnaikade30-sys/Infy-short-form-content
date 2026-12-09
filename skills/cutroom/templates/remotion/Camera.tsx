import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { anim, EASE, DUR, lerp, ms, FPS } from "./motion";

export type Rect = { x: number; y: number; w: number; h: number };

export type Shot = {
  /** when this framing is reached, in ms from the scene start */
  at: number;
  /** what to frame. Omit for the full composition. */
  target?: Rect;
  /** breathing room around the target, in composition px */
  padding?: number;
  dur?: number;
  ease?: (x: number) => number;
  /** hard cut to this framing instead of moving to it */
  cut?: boolean;
  /**
   * Scale added per second while this framing is held. A completely still
   * frame reads as a bug, and the freeze check in review.py flags it. One to
   * three percent over a hold is invisible as movement and alive as a frame.
   * Set 0 to hold truly still, for a beat that is deliberately frozen.
   */
  drift?: number;
};

export type Framing = { scale: number; x: number; y: number };

/**
 * Work out a framing from an element's bounds rather than scaling the whole
 * composition by a number somebody guessed.
 *
 * The scale is clamped so the framed rect plus its padding always fits, and
 * the translation is clamped so the composition never pulls away from the
 * frame edge - which is what produces a zoom that crops elements off.
 */
export const frameRect = (
  stage: { w: number; h: number },
  target: Rect | undefined,
  padding = 48,
  maxScale = 2.6,
): Framing => {
  if (!target) return { scale: 1, x: 0, y: 0 };
  const wantW = target.w + padding * 2;
  const wantH = target.h + padding * 2;
  const scale = Math.max(1, Math.min(maxScale, Math.min(stage.w / wantW, stage.h / wantH)));

  // Centre the target, then pull back inside the composition's own edges.
  const cx = target.x + target.w / 2;
  const cy = target.y + target.h / 2;
  let x = stage.w / 2 - cx * scale;
  let y = stage.h / 2 - cy * scale;
  const minX = stage.w - stage.w * scale;
  const minY = stage.h - stage.h * scale;
  x = Math.min(0, Math.max(minX, x));
  y = Math.min(0, Math.max(minY, y));
  return { scale, x, y };
};

const mix = (a: Framing, b: Framing, p: number): Framing => ({
  scale: lerp(a.scale, b.scale, p),
  x: lerp(a.x, b.x, p),
  y: lerp(a.y, b.y, p),
});

export const useFraming = (
  stage: { w: number; h: number },
  shots: Shot[],
  maxScale = 2.6,
): Framing => {
  const frame = useCurrentFrame();
  if (shots.length === 0) return { scale: 1, x: 0, y: 0 };
  const framings = shots.map((s) => frameRect(stage, s.target, s.padding ?? 48, maxScale));

  let current = framings[0];
  let heldFrom = 0;
  let heldIndex = 0;
  for (let i = 1; i < shots.length; i++) {
    const s = shots[i];
    if (s.cut) {
      if (frame >= ms(s.at)) {
        current = framings[i];
        heldFrom = ms(s.at);
        heldIndex = i;
      }
      continue;
    }
    // `at` is when the framing is REACHED, so the move runs up to it.
    const dur = s.dur ?? DUR.camera;
    const p = anim(frame, {
      at: Math.max(0, s.at - dur),
      dur,
      ease: s.ease ?? EASE.inOut,
    });
    current = mix(current, framings[i], p);
    if (p >= 1) {
      heldFrom = ms(s.at);
      heldIndex = i;
    }
  }

  // Creep during a hold, around the point the shot is framing, so the frame
  // is never truly static.
  const held = shots[heldIndex];
  const rate = held?.drift ?? 0.012;
  if (rate > 0 && frame > heldFrom) {
    // No cap. Capping it meant a long hold went perfectly still the moment
    // the cap was reached, which is the fault this drift exists to prevent.
    const secs = (frame - heldFrom) / FPS;
    const grow = 1 + rate * secs;
    const cx = stage.w / 2;
    const cy = stage.h / 2;
    current = {
      scale: current.scale * grow,
      x: cx - (cx - current.x) * grow,
      y: cy - (cy - current.y) * grow,
    };
  }
  return current;
};

/**
 * Wraps the scene. Children are authored in composition coordinates and the
 * camera moves over them, so a target rect means the same thing at any zoom.
 */
export const Camera: React.FC<{
  stage: { w: number; h: number };
  shots: Shot[];
  maxScale?: number;
  children: React.ReactNode;
}> = ({ stage, shots, maxScale, children }) => {
  const f = useFraming(stage, shots, maxScale);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translate(${f.x.toFixed(2)}px, ${f.y.toFixed(2)}px) scale(${f.scale.toFixed(4)})`,
          transformOrigin: "0 0",
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Does this framing keep the rect fully on screen? Use it in a dev check. */
export const fits = (
  stage: { w: number; h: number },
  f: Framing,
  r: Rect,
): boolean => {
  const x0 = r.x * f.scale + f.x;
  const y0 = r.y * f.scale + f.y;
  return x0 >= -1 && y0 >= -1 && x0 + r.w * f.scale <= stage.w + 1 && y0 + r.h * f.scale <= stage.h + 1;
};
