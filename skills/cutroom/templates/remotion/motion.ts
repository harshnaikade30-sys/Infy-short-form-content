/**
 * The motion system. Everything is a pure function of the frame number, so a
 * render is identical on every machine and at every scrub position.
 *
 * Durations are in milliseconds and converted with ms(); the starting ranges
 * come from the brief and are meant to be adjusted to the narration, not
 * treated as fixed.
 */
import { interpolate, Easing } from "remotion";

export const FPS = 30;
export const ms = (milliseconds: number) => Math.round((milliseconds / 1000) * FPS);

/** Starting durations. Pick by what the thing is, then tune to the line. */
export const DUR = {
  /** a button lighting, a hover tint */
  feedback: 140,
  /** a small element arriving */
  reveal: 240,
  /** a line of text */
  text: 280,
  /** a card or panel moving or changing */
  panel: 400,
  /** a camera pan or zoom */
  camera: 700,
  /** a whole composition rearranging */
  composition: 800,
} as const;

/**
 * One ease-out for arrivals, one ease-in for exits, one ease-in-out for
 * camera. Using the same curves everywhere is most of what makes motion read
 * as one hand.
 */
export const EASE = {
  out: Easing.bezier(0.22, 1, 0.36, 1),
  in: Easing.bezier(0.4, 0, 1, 1),
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  /** For UI only. Product chrome never overshoots. */
  ui: Easing.bezier(0.3, 0, 0.2, 1),
} as const;

export type Phase = { at: number; dur?: number; ease?: (x: number) => number };

/** 0 to 1 across a phase, clamped at both ends. */
export const anim = (frame: number, { at, dur = DUR.reveal, ease = EASE.out }: Phase) =>
  interpolate(frame, [ms(at), ms(at) + ms(dur)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: ease,
  });

/** 1 while inside the window, easing in and out at the edges. */
export const window_ = (
  frame: number,
  inAt: number,
  outAt: number,
  inDur = DUR.reveal,
  outDur = DUR.reveal,
) => anim(frame, { at: inAt, dur: inDur }) * (1 - anim(frame, { at: outAt, dur: outDur, ease: EASE.in }));

/**
 * A restrained settle: overshoots once by a few percent and lands. Never used
 * on product UI, which only eases.
 */
export const settle = (p: number, overshoot = 0.06) => {
  if (p >= 1) return 1;
  const e = EASE.out(p);
  return e + overshoot * Math.sin(Math.PI * p) * (1 - p);
};

/** Staggered entrances: 200-400ms apart reads as deliberate, faster as a glitch. */
export const stagger = (index: number, gap = 160) => index * gap;

export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

/**
 * Every animation must have somewhere to land. A phase that is still running
 * when its scene ends reads as the animation stopping midway - the single
 * most common fault the frame review catches.
 */
export const endsWithin = (phase: Phase, sceneDurMs: number) =>
  phase.at + (phase.dur ?? DUR.reveal) <= sceneDurMs;

/**
 * Give the viewer time: a second, plus 0.3s a word, for everything readable on
 * screen at once. Use it to size a hold, never to speed an animation up.
 */
export const readingMs = (text: string) =>
  1000 + 300 * text.trim().split(/\s+/).filter(Boolean).length;
