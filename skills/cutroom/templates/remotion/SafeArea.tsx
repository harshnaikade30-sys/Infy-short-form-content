import React from "react";
import { AbsoluteFill } from "remotion";
import { fmt } from "./theme";

/**
 * Dev-only overlay showing the platform-unsafe margins and the caption baseline.
 * Never leave this enabled in a render handed to the user.
 */
export const SafeArea: React.FC<{ show?: boolean }> = ({ show = false }) => {
  if (!show) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: fmt.width * fmt.safe.x, right: fmt.width * fmt.safe.x,
          top: fmt.height * fmt.safe.top, bottom: fmt.height * fmt.safe.bottom,
          border: "2px dashed rgba(255,0,110,0.75)",
        }}
      />
      <div
        style={{
          position: "absolute", left: 0, right: 0,
          top: fmt.height * fmt.captionBaseline,
          borderTop: "2px solid rgba(0,200,255,0.75)",
        }}
      />
    </AbsoluteFill>
  );
};
