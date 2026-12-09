import React from "react";
import { AbsoluteFill, Composition, Img, staticFile } from "remotion";
import { brand } from "./theme";

/**
 * Covers are rendered as Remotion stills so they are brand-locked and
 * reproducible — the same brief produces the same cover on any machine.
 *
 * Render:
 *   npx remotion still Thumbnail out/cover.png --props=./thumb.json
 *
 * Then run scripts/make_thumbnail.py --check to see every crop the platform
 * applies before calling it done.
 */

export const THUMB_SIZES = {
  landscape: { width: 1280, height: 720 },
  vertical: { width: 1080, height: 1920 },
  square: { width: 1080, height: 1080 },
} as const;

export type ThumbFormat = keyof typeof THUMB_SIZES;

export type ThumbnailProps = {
  format: ThumbFormat;
  heroSrc: string;
  /** 3-6 words landscape, 2-4 vertical. Never the title verbatim. */
  headline: string;
  /** The one or two words that carry the hook. */
  accent?: string;
  /** Dev aid: shows the crops that will be applied. Off for delivery. */
  showGuides?: boolean;
};

/**
 * Landscape puts text in the top third so it survives the TV 50% crop.
 * Vertical keeps everything inside the centre square, because the feed crops
 * to 4:5 and the profile grid to 1:1.
 */
const layout = (format: ThumbFormat) =>
  format === "landscape"
    ? { justifyContent: "flex-start" as const, paddingTop: "6%", paddingBottom: "0%" }
    : { justifyContent: "center" as const, paddingTop: "0%", paddingBottom: "0%" };

const CropGuides: React.FC<{ format: ThumbFormat }> = ({ format }) => {
  const line = (style: React.CSSProperties) => (
    <div style={{ position: "absolute", border: "3px dashed rgba(255,0,110,0.9)", ...style }} />
  );
  if (format === "landscape") {
    return <>{line({ left: 0, right: 0, top: 0, height: "50%" })}</>;
  }
  return (
    <>
      {line({ left: 0, right: 0, top: "23.4%", bottom: "23.4%" })}
      {line({ left: 0, right: 0, top: "14.6%", bottom: "14.6%" })}
    </>
  );
};

export const Thumbnail: React.FC<ThumbnailProps> = ({
  format, heroSrc, headline, accent, showGuides = false,
}) => {
  const fontSize = format === "landscape" ? 108 : 132;
  const parts = accent ? headline.split(accent) : [headline];

  return (
    <AbsoluteFill style={{ backgroundColor: brand.color.neutralRamp[11] }}>
      <Img src={heroSrc} style={{ width: "100%", height: "100%", objectFit: "cover" }} />

      {/* Separates the subject from the type. Clutter is the enemy; this is the
          cheapest way to make the main character obvious. */}
      <AbsoluteFill
        style={{
          background:
            format === "landscape"
              ? "linear-gradient(to bottom, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0) 55%)"
              : "linear-gradient(to bottom, rgba(0,0,0,0) 18%, rgba(0,0,0,0.68) 50%, rgba(0,0,0,0) 82%)",
        }}
      />

      <AbsoluteFill
        style={{
          alignItems: "center", textAlign: "center",
          paddingLeft: "7%", paddingRight: "7%",
          ...layout(format),
        }}
      >
        <div
          style={{
            fontFamily: brand.type.families.display,
            fontWeight: brand.type.weights.black,
            fontSize, lineHeight: 1.02, letterSpacing: "-0.035em",
            color: brand.color.text.onDark,
            textWrap: "balance",
            textShadow: "0 4px 24px rgba(0,0,0,0.45)",
          }}
        >
          {accent ? (
            <>
              {parts[0]}
              <span style={{ color: brand.color.primary }}>{accent}</span>
              {parts.slice(1).join(accent)}
            </>
          ) : (
            headline
          )}
        </div>
      </AbsoluteFill>

      {showGuides ? <CropGuides format={format} /> : null}
    </AbsoluteFill>
  );
};

/** Register alongside the Edit composition in Root.tsx. */
export const ThumbnailComposition: React.FC<{ format: ThumbFormat }> = ({ format }) => (
  <Composition
    id="Thumbnail"
    component={Thumbnail}
    durationInFrames={1}
    fps={30}
    width={THUMB_SIZES[format].width}
    height={THUMB_SIZES[format].height}
    defaultProps={{
      format,
      heroSrc: staticFile("thumbnail/candidates/candidate-01.png"),
      headline: "",
      accent: undefined,
      showGuides: false,
    } as ThumbnailProps}
  />
);
