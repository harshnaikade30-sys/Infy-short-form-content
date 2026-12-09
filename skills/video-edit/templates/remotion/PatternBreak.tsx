import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, useCurrentFrame, Easing } from "remotion";
import { fmt, ms, EASE_OUT } from "./theme";

export type TrackPoint = { frame: number; x: number; y: number };

/**
 * Key 3 — the pattern break.
 *
 * Used on the line that undercuts what came before. Instead of adding a
 * graphic it takes things away: the subject locks to frame centre, the image
 * desaturates, and the voice gets reverb. The absence is the point.
 *
 * Reverb is an audio step, not a visual one — apply it in the sound pass with
 * ffmpeg's `aecho`/`afreqshift` chain over this range. This component only
 * handles picture.
 *
 * `track` holds the subject position per frame, normalised 0-1, from a face
 * tracker or marked by hand. Without it the shot is scaled and held static,
 * which reads as a deliberate push-in rather than true tracking — acceptable,
 * but say so rather than implying the subject is being tracked.
 */
export const PatternBreak: React.FC<{
  src: string;
  track?: TrackPoint[];
  zoom?: number;
  desaturateTo?: number;
  rampMs?: number;
}> = ({ src, track, zoom = 1.25, desaturateTo = 0.15, rampMs = 400 }) => {
  const frame = useCurrentFrame();

  const ramp = interpolate(frame, [0, ms(rampMs)], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(...EASE_OUT),
  });
  const saturation = interpolate(ramp, [0, 1], [1, desaturateTo]);
  const scale = interpolate(ramp, [0, 1], [1, zoom]);

  // Hold the tracked point at frame centre by translating the opposite way.
  let dx = 0;
  let dy = 0;
  if (track && track.length > 0) {
    const sorted = [...track].sort((a, b) => a.frame - b.frame);
    const after = sorted.find((p) => p.frame >= frame) ?? sorted[sorted.length - 1];
    const before = [...sorted].reverse().find((p) => p.frame <= frame) ?? sorted[0];
    const span = after.frame - before.frame;
    const mix = span === 0 ? 0 : (frame - before.frame) / span;
    const x = before.x + (after.x - before.x) * mix;
    const y = before.y + (after.y - before.y) * mix;
    dx = (0.5 - x) * fmt.width * ramp;
    dy = (0.5 - y) * fmt.height * ramp;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translate(${dx}px, ${dy}px) scale(${scale})`,
          filter: `saturate(${saturation})`,
        }}
      >
        <OffthreadVideo src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
