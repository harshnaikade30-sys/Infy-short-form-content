import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

/**
 * Compositions. The failure these exist to prevent is the one reviewers see
 * first: the same big panel on a flat ground, scene after scene, with a camera
 * push standing in for a new idea.
 *
 * Each layout owns its regions, so a title cannot land on top of a heading
 * that belongs to the content - the collision that shows up at every cut when
 * everything is positioned absolutely by hand.
 */

export type Region = { x: number; y: number; w: number; h: number };

export const SAFE = {
  vertical: { top: 0.14, bottom: 0.22, x: 0.06 },
  landscape: { top: 0.06, bottom: 0.10, x: 0.06 },
  square: { top: 0.08, bottom: 0.12, x: 0.06 },
} as const;

const band = (
  stage: { w: number; h: number },
  topFrac: number,
  heightFrac: number,
  sideFrac: number,
): Region => ({
  x: stage.w * sideFrac,
  y: stage.h * topFrac,
  w: stage.w * (1 - sideFrac * 2),
  h: stage.h * heightFrac,
});

const asStyle = (r: Region): React.CSSProperties => ({
  position: "absolute",
  left: r.x,
  top: r.y,
  width: r.w,
  height: r.h,
  boxSizing: "border-box",
});

/** Title above, subject below. The regions do not overlap, by construction. */
export const TitleOverSubject: React.FC<{
  stage: { w: number; h: number };
  title: React.ReactNode;
  subject: React.ReactNode;
  titleFrac?: number;
}> = ({ stage, title, subject, titleFrac = 0.17 }) => {
  const s = SAFE.vertical;
  const t = band(stage, s.top, titleFrac, s.x);
  const body = band(stage, s.top + titleFrac + 0.02, 1 - s.top - s.bottom - titleFrac - 0.02, 0);
  return (
    <AbsoluteFill>
      <div style={{ ...asStyle(body), overflow: "visible" }}>{subject}</div>
      <div style={{ ...asStyle(t), display: "flex", alignItems: "flex-end" }}>{title}</div>
    </AbsoluteFill>
  );
};

/** Product above, presenter below - the split that reads best on a phone. */
export const SplitStack: React.FC<{
  stage: { w: number; h: number };
  top: React.ReactNode;
  bottom: React.ReactNode;
  ratio?: number;
}> = ({ stage, top, bottom, ratio = 0.52 }) => {
  const s = SAFE.vertical;
  const usable = 1 - s.top - s.bottom;
  return (
    <AbsoluteFill>
      <div style={{ ...asStyle(band(stage, s.top, usable * ratio, 0)), overflow: "hidden" }}>{top}</div>
      <div style={{ ...asStyle(band(stage, s.top + usable * ratio, usable * (1 - ratio), 0)), overflow: "hidden" }}>
        {bottom}
      </div>
    </AbsoluteFill>
  );
};

/** One element, very large. For the detail that carries the beat. */
export const Detail: React.FC<{
  stage: { w: number; h: number };
  children: React.ReactNode;
  caption?: React.ReactNode;
}> = ({ stage, children, caption }) => {
  const s = SAFE.vertical;
  return (
    <AbsoluteFill>
      <div
        style={{
          ...asStyle(band(stage, s.top + 0.06, 1 - s.top - s.bottom - 0.14, s.x)),
          display: "grid",
          placeItems: "center",
        }}
      >
        {children}
      </div>
      {caption ? (
        <div style={{ ...asStyle(band(stage, 1 - s.bottom - 0.08, 0.07, s.x)), display: "flex", alignItems: "center", justifyContent: "center" }}>
          {caption}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** Two states of one thing, stacked. Equal weight, one arrow between them. */
export const BeforeAfter: React.FC<{
  stage: { w: number; h: number };
  before: React.ReactNode;
  after: React.ReactNode;
  beforeLabel?: React.ReactNode;
  afterLabel?: React.ReactNode;
}> = ({ stage, before, after, beforeLabel, afterLabel }) => {
  const s = SAFE.vertical;
  const usable = 1 - s.top - s.bottom;
  const halfH = usable * 0.46;
  return (
    <AbsoluteFill>
      <div style={asStyle(band(stage, s.top, halfH, s.x))}>
        {beforeLabel}
        {before}
      </div>
      <div
        style={{
          ...asStyle(band(stage, s.top + halfH, usable * 0.08, s.x)),
          display: "grid",
          placeItems: "center",
        }}
      >
        <svg width="40" height="56" viewBox="0 0 40 56" aria-hidden="true">
          <path d="M20 4v44m0 0l-10-11m10 11l10-11" fill="none" stroke="#8C8C8C" strokeWidth="4"
                strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
      <div style={asStyle(band(stage, s.top + halfH + usable * 0.08, halfH, s.x))}>
        {afterLabel}
        {after}
      </div>
    </AbsoluteFill>
  );
};

/** The thesis line, alone. Nothing else in the frame. */
export const FullScreenType: React.FC<{
  stage: { w: number; h: number };
  children: React.ReactNode;
  background?: string;
  align?: "center" | "left";
}> = ({ stage, children, background = "#141414", align = "left" }) => {
  const s = SAFE.vertical;
  return (
    <AbsoluteFill style={{ background }}>
      <div
        style={{
          ...asStyle(band(stage, s.top + 0.08, 1 - s.top - s.bottom - 0.16, s.x + 0.02)),
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: align === "center" ? "center" : "flex-start",
          textAlign: align,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};

/** A screen with something floating in front of it, for depth. */
export const Layered: React.FC<{
  back: React.ReactNode;
  front: React.ReactNode;
  dim?: number;
}> = ({ back, front, dim = 0.18 }) => (
  <AbsoluteFill>
    <AbsoluteFill>{back}</AbsoluteFill>
    <AbsoluteFill style={{ background: `rgba(10,16,24,${dim})` }} />
    <AbsoluteFill>{front}</AbsoluteFill>
  </AbsoluteFill>
);

/** Have two scenes in a row used the same composition? */
export const repeatsLayout = (used: string[]): number[] =>
  used.map((l, i) => (i > 0 && l === used[i - 1] ? i : -1)).filter((i) => i >= 0);

/**
 * Keeps a scene alive.
 *
 * A scene with no camera is the commonest source of a dead-frozen stretch:
 * the entrances land in the first second and then nothing moves at all for
 * the rest of the shot. review.py reports it as a frozen section, and a
 * viewer reads it as the video having stalled.
 *
 * The movement has to be big enough to survive pixel quantisation. At a 0.5
 * preview scale a drift of about two pixels a second rounds to the same
 * pixels for frames at a time, which produces genuinely identical frames - so
 * the subtlety that looks right in theory reads as a freeze in the file.
 * Three percent with a 16px travel is still invisible as movement and does
 * survive. Use `amount: 0` only for a beat that is deliberately frozen.
 */
export const Alive: React.FC<{
  children: React.ReactNode;
  /** total scale added across `overSec` seconds */
  amount?: number;
  overSec?: number;
  fps?: number;
  drift?: [number, number];
}> = ({ children, amount = 0.03, overSec = 6, fps = 30, drift = [0, -16] }) => {
  const frame = useCurrentFrame();
  // Not clamped at 1: a hold longer than `overSec` must keep moving, or it
  // goes still exactly when the cap is reached.
  const p = frame / (overSec * fps);
  const scale = 1 + amount * p;
  const [dx, dy] = drift;
  return (
    <AbsoluteFill
      style={{
        transform: `translate(${(dx * p).toFixed(2)}px, ${(dy * p).toFixed(2)}px) scale(${scale.toFixed(4)})`,
        transformOrigin: "50% 50%",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
