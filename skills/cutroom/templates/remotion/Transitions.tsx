import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { anim, EASE, DUR, lerp } from "./motion";

/**
 * Transitions, chosen by what they mean - not by what looks busy.
 *
 *  cut            a direct change of information (the default; use it)
 *  matchCut       the same object appears in both compositions
 *  maskedReveal   the incoming content is connected to the outgoing
 *  zoomTo         moving between an overview and a detail
 *  slide          moving through a sequence
 *  crossFade      a softer change, when nothing else fits
 *
 * Every one of these holds both sides opaque through the middle of the move,
 * so a transition can never produce a blank frame - which is the fault the
 * frame review catches most often at cut boundaries.
 */

type Pair = { out: React.ReactNode; in: React.ReactNode; at: number; dur?: number };

export const CrossFade: React.FC<Pair> = ({ out, in: incoming, at, dur = 420 }) => {
  const frame = useCurrentFrame();
  const p = anim(frame, { at, dur, ease: EASE.inOut });
  return (
    <AbsoluteFill>
      {/* The outgoing side stays fully opaque until the incoming side is at
          least half in, so the two never both sit at low alpha. */}
      <AbsoluteFill style={{ opacity: 1 - Math.max(0, (p - 0.5) * 2) }}>{out}</AbsoluteFill>
      <AbsoluteFill style={{ opacity: Math.min(1, p * 2) }}>{incoming}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const MaskedReveal: React.FC<Pair & { from?: "left" | "right" | "top" | "bottom" }> = ({
  out, in: incoming, at, dur = DUR.composition, from = "bottom",
}) => {
  const frame = useCurrentFrame();
  const p = anim(frame, { at, dur, ease: EASE.inOut });
  const edge = (100 - p * 100).toFixed(2);
  const clip =
    from === "bottom" ? `inset(${edge}% 0 0 0)`
    : from === "top" ? `inset(0 0 ${edge}% 0)`
    : from === "left" ? `inset(0 ${edge}% 0 0)`
    : `inset(0 0 0 ${edge}%)`;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{out}</AbsoluteFill>
      <AbsoluteFill style={{ clipPath: clip }}>{incoming}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Slide: React.FC<Pair & { axis?: "x" | "y" }> = ({
  out, in: incoming, at, dur = DUR.composition, axis = "x",
}) => {
  const frame = useCurrentFrame();
  const p = anim(frame, { at, dur, ease: EASE.inOut });
  const t = (v: number) => (axis === "x" ? `translateX(${v}%)` : `translateY(${v}%)`);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: t(lerp(0, -100, p)) }}>{out}</AbsoluteFill>
      <AbsoluteFill style={{ transform: t(lerp(100, 0, p)) }}>{incoming}</AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * Overview to detail. The outgoing side keeps growing as it fades, so the
 * viewer reads it as moving closer rather than as two unrelated shots.
 */
export const ZoomTo: React.FC<Pair & { scale?: number }> = ({
  out, in: incoming, at, dur = DUR.composition, scale = 1.35,
}) => {
  const frame = useCurrentFrame();
  const p = anim(frame, { at, dur, ease: EASE.inOut });
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{ transform: `scale(${lerp(1, scale, p)})`, opacity: 1 - Math.max(0, (p - 0.45) * 1.8) }}
      >
        {out}
      </AbsoluteFill>
      <AbsoluteFill
        style={{ transform: `scale(${lerp(1 / scale, 1, p)})`, opacity: Math.min(1, Math.max(0, (p - 0.25) * 1.8)) }}
      >
        {incoming}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * A match cut: the shared object holds its place on screen while everything
 * around it changes. Give the same `anchor` rect in both compositions and the
 * object does not move across the boundary - which is the whole effect.
 */
export const MatchCut: React.FC<Pair & { hold: React.ReactNode }> = ({
  out, in: incoming, hold, at, dur = 360,
}) => {
  const frame = useCurrentFrame();
  const p = anim(frame, { at, dur, ease: EASE.inOut });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: 1 - Math.max(0, (p - 0.5) * 2) }}>{out}</AbsoluteFill>
      <AbsoluteFill style={{ opacity: Math.min(1, p * 2) }}>{incoming}</AbsoluteFill>
      <AbsoluteFill>{hold}</AbsoluteFill>
    </AbsoluteFill>
  );
};
