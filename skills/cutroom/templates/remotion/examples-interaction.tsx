/**
 * A worked interaction scene, rendered and frame-checked.
 *
 * It is here because it is the shortest honest answer to "how do these fit
 * together": geometry from layout.ts (never typed by hand), camera framed
 * from a rect, a cursor whose dead click looks different from its live one,
 * and an outline highlight that leaves the card's own text readable.
 *
 * Render it: python scripts/render.py Demo --out 04_output/preview/test.mp4
 */
import React from "react";
import { Composition, AbsoluteFill, useCurrentFrame } from "remotion";
import { Camera, frameRect } from "./Camera";
import { Cursor, centerOf, DeadTarget } from "./Cursor";
import { Highlight } from "./Highlight";
import { window_ } from "./motion";
import { STAGE, WIN, cardRect, nibRect, cardLabelRect, winStyle, cardStyle } from "./layout";

const ASG = 1;

const Card: React.FC<{ tag: string; value: string; nib?: boolean }> = ({ tag, value, nib }) => (
  <div style={{ ...cardStyle, fontFamily: "sans-serif" }}>
    <div style={{ fontSize: 28, color: "#595959" }}>{tag}</div>
    <div style={{ fontSize: 58, fontWeight: 600, color: "#141414", marginTop: 8 }}>{value}</div>
    {nib ? (
      <svg style={{ position: "absolute", right: 42, bottom: 42, width: 44, height: 44 }} viewBox="0 0 44 44">
        <path d="M14 10 L30 22 L14 34" fill="none" stroke="#8C8C8C" strokeWidth="4" strokeLinecap="round" />
      </svg>
    ) : null}
  </div>
);

const Demo: React.FC = () => {
  const frame = useCurrentFrame();
  const card = cardRect(ASG);
  const shots = [{ at: 0 }, { at: 1400, target: card, padding: 70 }, { at: 5200, target: card, padding: 70 }];
  const f = frameRect(STAGE, card, 70);
  return (
    <AbsoluteFill style={{ background: "#FAFAFA" }}>
      <Camera stage={STAGE} shots={shots}>
        <AbsoluteFill>
          <div style={{ ...winStyle, padding: WIN.pad, display: "flex", flexDirection: "column", gap: WIN.gap }}>
            <div style={{ height: WIN.headerH - WIN.pad, fontFamily: "sans-serif" }}>
              <div style={{ fontSize: 46, fontWeight: 600, color: "#141414" }}>Good morning, Aditya</div>
              <div style={{ fontSize: 28, color: "#595959", marginTop: 8 }}>Tuesday, 12 March</div>
            </div>
            <Card tag="Courses" value="4 active" />
            <DeadTarget at={2600}><Card tag="Assignments" value="3 due" nib /></DeadTarget>
            <Card tag="Attendance" value="86%" />
          </div>
          <Highlight rect={card} inAt={3600} outAt={4600} mode="outline" />
        </AbsoluteFill>
      </Camera>
      <Cursor
        start={[820, 700]}
        moves={[
          { at: 2500, to: centerOf(cardLabelRect(ASG)), bow: 0.12 },
          { at: 4900, to: centerOf(nibRect(ASG)), bow: 0.16 },
        ]}
        clicks={[{ at: 2600, responds: false }, { at: 5000, responds: true }]}
        cameraScale={f.scale}
      />
      <div style={{ position: "absolute", left: 72, right: 72, top: 300, fontFamily: "sans-serif",
        fontSize: 54, fontWeight: 700, color: "#141414", opacity: window_(frame, 200, 5400, 300, 300) }}>
        The heading does nothing.
      </div>
    </AbsoluteFill>
  );
};

export const RemotionRoot: React.FC = () => (
  <Composition id="Demo" component={Demo} durationInFrames={180} fps={30} width={1080} height={1920} />
);
