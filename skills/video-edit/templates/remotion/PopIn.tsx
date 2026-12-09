import React from "react";
import { interpolate, useCurrentFrame, Easing } from "remotion";
import { brand, ms, EASE_OUT, EASE_IN } from "./theme";

/**
 * The one entrance animation in this style: scale + opacity + blur, ease-out.
 * Every graphic uses it. Do not write bespoke entrances per component.
 */
export const PopIn: React.FC<{
  children: React.ReactNode;
  delayMs?: number;
  outAtMs?: number;
  style?: React.CSSProperties;
}> = ({ children, delayMs = 0, outAtMs, style }) => {
  const frame = useCurrentFrame();
  const { popIn, popOut } = brand.motion;
  const start = ms(delayMs);
  const inEnd = start + ms(popIn.durationMs);

  const ease = Easing.bezier(...EASE_OUT);
  const progress = interpolate(frame, [start, inEnd], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease,
  });

  let opacity = interpolate(progress, [0, 1], [popIn.opacityFrom, 1]);
  let scale = interpolate(progress, [0, 1], [popIn.scaleFrom, 1]);
  let blur = interpolate(progress, [0, 1], [popIn.blurFromPx, 0]);

  if (outAtMs !== undefined) {
    const outStart = ms(outAtMs);
    const outEnd = outStart + ms(popOut.durationMs);
    const leaving = interpolate(frame, [outStart, outEnd], [0, 1], {
      extrapolateLeft: "clamp", extrapolateRight: "clamp",
      easing: Easing.bezier(...EASE_IN),
    });
    opacity *= interpolate(leaving, [0, 1], [1, popOut.opacityTo]);
    scale *= interpolate(leaving, [0, 1], [1, popOut.scaleTo]);
    blur += leaving * 6;
  }

  return (
    <div style={{ opacity, transform: `scale(${scale})`, filter: `blur(${blur}px)`, ...style }}>
      {children}
    </div>
  );
};
