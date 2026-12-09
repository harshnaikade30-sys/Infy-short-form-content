import React from "react";
import { Composition, AbsoluteFill, OffthreadVideo, staticFile } from "remotion";
import { loadFont as loadPoppins } from "@remotion/google-fonts/Poppins";
import { loadFont as loadGaramond } from "@remotion/google-fonts/EBGaramond";
import { fmt, FPS, FORMAT } from "./theme";
import { Captions, CaptionCard } from "./Captions";
import { SafeArea } from "./SafeArea";
import { ThumbnailComposition } from "./Thumbnail";

// Load before any composition registers, or the first frames render in a
// fallback face and the style silently drifts.
loadPoppins();
loadGaramond();

/**
 * Claude replaces the body of <Edit/> with one <Sequence> per beat of the
 * filled edit-plan.md, in plan order.
 *
 * Conventions:
 *  - A-roll runs underneath for the whole piece; full-screen scenes cover it.
 *  - Captions render on top of everything except full-screen text scenes.
 *  - Every Sequence's `from` and `durationInFrames` come from the plan timings.
 */

export type EditProps = {
  aRollSrc: string;
  captions: CaptionCard[];
  showSafeArea?: boolean;
};

export const Edit: React.FC<EditProps> = ({ aRollSrc, captions, showSafeArea }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <OffthreadVideo src={aRollSrc} style={{ width: "100%", height: "100%", objectFit: "cover" }} />

    {/*
      Scene sequences go here, e.g.:

      <Sequence from={ms(0)} durationInFrames={ms(2600)}>
        <NotificationPop title="Payment received" body="$2,400 from a new client" />
      </Sequence>
    */}

    <Captions cards={captions} />
    <SafeArea show={showSafeArea} />
  </AbsoluteFill>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Edit"
      component={Edit}
      durationInFrames={FPS * 60}
      fps={FPS}
      width={fmt.width}
      height={fmt.height}
      defaultProps={{
        aRollSrc: staticFile("rough-cut.mp4"),
        captions: [] as CaptionCard[],
        showSafeArea: false,
      }}
    />
    <ThumbnailComposition format={FORMAT} />
  </>
);
