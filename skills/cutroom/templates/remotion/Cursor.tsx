import React from "react";
import { useCurrentFrame } from "remotion";
import { Rect } from "./Camera";
import { anim, EASE, DUR, lerp, ms, clamp01 } from "./motion";

export type Point = [number, number];

export type Move = {
  /** when the cursor ARRIVES here, in ms from the scene start */
  at: number;
  to: Point;
  /** how far the path bows away from a straight line, 0 to about 0.25 */
  bow?: number;
  dur?: number;
};

export type Click = {
  at: number;
  /**
   * Whether anything happened. A click that does nothing is a point being
   * made, not a bug - so it gets its own treatment rather than looking
   * identical to one that worked.
   */
  responds?: boolean;
};

export const centerOf = (r: Rect, dx = 0, dy = 0): Point =>
  [r.x + r.w / 2 + dx, r.y + r.h / 2 + dy];

const bezier = (a: Point, b: Point, bow: number, p: number): Point => {
  const mx = (a[0] + b[0]) / 2;
  const my = (a[1] + b[1]) / 2;
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  // Control point pushed perpendicular to the travel, so the path arcs.
  const cx = mx - dy * bow;
  const cy = my + dx * bow;
  const q = 1 - p;
  return [
    q * q * a[0] + 2 * q * p * cx + p * p * b[0],
    q * q * a[1] + 2 * q * p * cy + p * p * b[1],
  ];
};

/**
 * The cursor. Defaults to 44px on screen, which is roughly a real pointer at
 * phone viewing size - a cursor drawn at its desktop pixel size disappears in
 * a vertical video, and the interaction becomes impossible to follow.
 *
 * Pass the camera scale so it stays the same size on screen however far the
 * camera has pushed in.
 */
export const Cursor: React.FC<{
  start: Point;
  moves: Move[];
  clicks?: Click[];
  size?: number;
  cameraScale?: number;
  color?: string;
  visibleUntil?: number;
}> = ({ start, moves, clicks = [], size = 44, cameraScale = 1, color = "#1F1F1F", visibleUntil }) => {
  const frame = useCurrentFrame();

  let pos: Point = start;
  let from: Point = start;
  for (const m of moves) {
    const dur = m.dur ?? DUR.panel + 200;
    const p = anim(frame, { at: Math.max(0, m.at - dur), dur, ease: EASE.out });
    pos = bezier(from, m.to, m.bow ?? 0.1, p);
    if (p >= 1) from = m.to;
  }

  // Press dip and the ring, per click.
  let press = 0;
  const rings: { p: number; responds: boolean }[] = [];
  for (const c of clicks) {
    const d = (frame - ms(c.at)) / ms(260);
    if (d >= 0 && d <= 1) {
      rings.push({ p: clamp01(d), responds: c.responds !== false });
      press = Math.max(press, Math.sin(Math.PI * clamp01(d * 2)) * 0.12);
    }
  }

  const visible = visibleUntil === undefined ? 1 : 1 - anim(frame, { at: visibleUntil, dur: 220, ease: EASE.in });
  const s = size / cameraScale;

  return (
    <div
      style={{
        position: "absolute",
        left: pos[0],
        top: pos[1],
        transform: `translate(-18%, -12%) scale(${(1 - press).toFixed(3)})`,
        transformOrigin: "20% 15%",
        opacity: visible,
        pointerEvents: "none",
      }}
    >
      {rings.map((r, i) => {
        // A click that gets no response still shows the ring - the viewer has
        // to see that the attempt was made - but it stays grey and shrinks
        // away instead of blooming, so the absence of a result reads as the
        // point rather than as a missed frame.
        const span = r.responds ? lerp(0.6, 2.6, EASE.out(r.p)) : lerp(0.6, 1.3, EASE.out(r.p));
        const fade = r.responds ? 1 - r.p : (1 - r.p) * 0.85;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: s,
              height: s,
              marginLeft: -s / 2 + s * 0.2,
              marginTop: -s / 2 + s * 0.15,
              borderRadius: "50%",
              border: `${Math.max(2, s * 0.07)}px solid ${r.responds ? color : "#8C8C8C"}`,
              transform: `scale(${span.toFixed(3)})`,
              opacity: fade.toFixed(3),
            }}
          />
        );
      })}
      <svg width={s} height={s} viewBox="0 0 24 24" style={{ display: "block" }}>
        <path
          d="M5 2 L5 19 L9.2 15.1 L11.8 21 L14.6 19.8 L12 14 L18 13.6 Z"
          fill={color}
          stroke="#FFFFFF"
          strokeWidth="1.4"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
};

/**
 * The visual answer to "I clicked and nothing happened". Put it on the element
 * that was clicked: it twitches once and stops, which reads as a dead target
 * without inventing an error state the product does not have.
 */
export const DeadTarget: React.FC<{
  at: number;
  children: React.ReactNode;
}> = ({ at, children }) => {
  const frame = useCurrentFrame();
  const p = anim(frame, { at, dur: 260, ease: EASE.out });
  const shake = p > 0 && p < 1 ? Math.sin(p * Math.PI * 3) * (1 - p) * 3 : 0;
  return <div style={{ transform: `translateX(${shake.toFixed(2)}px)` }}>{children}</div>;
};
