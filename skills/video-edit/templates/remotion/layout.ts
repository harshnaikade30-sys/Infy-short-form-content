import type React from "react";
/**
 * Layout geometry, computed once and used by BOTH the markup and the camera.
 *
 * The bug this file exists to prevent: typing a rect for the camera or a
 * highlight by hand, from a number worked out on paper, while the markup
 * derives its real position from padding and gaps. The two drift, and the
 * result is a highlight sitting half over the wrong card or a zoom framing
 * nothing. It is invisible in code review and obvious in a rendered frame.
 *
 * Rule: nothing that needs a rect may type one. Ask this file.
 */
import { Rect } from "./Camera";

export const STAGE = { w: 1080, h: 1920 } as const;

/** The app surface. Change these and every derived rect follows. */
export const WIN = {
  x: 60,
  y: 600,
  w: 960,
  pad: 54,
  headerH: 148,
  gap: 26,
} as const;

export const CARD = {
  h: 220,
  radius: 42,
  pad: 42,
  /** the small corner arrow */
  nib: 44,
} as const;

/** The nth card in the stack, counting from 0. */
export const cardRect = (index: number): Rect => ({
  x: WIN.x + WIN.pad,
  y: WIN.y + WIN.headerH + index * (CARD.h + WIN.gap),
  w: WIN.w - WIN.pad * 2,
  h: CARD.h,
});

/** The corner arrow inside the nth card. */
export const nibRect = (index: number): Rect => {
  const c = cardRect(index);
  return {
    x: c.x + c.w - CARD.pad - CARD.nib,
    y: c.y + c.h - CARD.pad - CARD.nib,
    w: CARD.nib,
    h: CARD.nib,
  };
};

/** The label row near the top of the nth card - what a cursor clicks first. */
export const cardLabelRect = (index: number): Rect => {
  const c = cardRect(index);
  return { x: c.x + CARD.pad, y: c.y + CARD.pad, w: c.w - CARD.pad * 2, h: 34 };
};

export const windowRect = (cards: number): Rect => ({
  x: WIN.x,
  y: WIN.y,
  w: WIN.w,
  h: WIN.headerH + cards * CARD.h + (cards - 1) * WIN.gap + WIN.pad,
});

/** Styles the markup uses, so the numbers above are the only source. */
export const winStyle: React.CSSProperties = {
  position: "absolute",
  left: WIN.x,
  top: WIN.y,
  width: WIN.w,
  boxSizing: "border-box",
  background: "#fff",
  borderRadius: CARD.radius,
  boxShadow: "0 18px 48px -14px rgba(0,23,61,.16)",
};

export const cardStyle: React.CSSProperties = {
  position: "relative",
  boxSizing: "border-box",
  height: CARD.h,
  border: "3px solid #D9D9D9",
  borderRadius: CARD.radius,
  padding: CARD.pad,
  background: "#fff",
};
