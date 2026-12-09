import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { brand, fmt, FPS } from "./theme";
import { PopIn } from "./PopIn";

export type CaptionToken = { text: string; accent?: boolean };
export type CaptionCard = { startSec: number; endSec: number; tokens: CaptionToken[] };

const Scrim: React.FC = () => (
  <div
    style={{
      position: "absolute", left: 0, right: 0,
      top: fmt.height * (2 / 3), bottom: 0,
      background: "linear-gradient(to bottom, rgba(0,0,0,0) 0%, rgba(0,0,0,0.55) 100%)",
      backdropFilter: "blur(12px)",
      WebkitMaskImage: "linear-gradient(to bottom, rgba(0,0,0,0) 0%, rgba(0,0,0,1) 45%)",
    }}
  />
);

const Card: React.FC<{ tokens: CaptionToken[] }> = ({ tokens }) => (
  <AbsoluteFill>
    <Scrim />
    <div
      style={{
        position: "absolute",
        left: fmt.width * fmt.safe.x, right: fmt.width * fmt.safe.x,
        top: fmt.height * fmt.captionBaseline,
        transform: "translateY(-50%)",
        textAlign: "center",
      }}
    >
      {/* PopIn sits inside the Sequence, so its frame count restarts per card. */}
      <PopIn>
        <span>
          {tokens.map((token, i) => (
            <span
              key={i}
              style={{
                fontFamily: token.accent
                  ? brand.type.families.accent
                  : brand.type.families.body,
                fontWeight: token.accent
                  ? brand.type.weights.regular
                  : brand.type.weights.semibold,
                fontStyle: token.accent ? "italic" : "normal",
                color: token.accent ? brand.color.primary : brand.color.text.onDark,
                fontSize: fmt.captionSize,
                lineHeight: 1.18,
                letterSpacing: "-0.01em",
                marginRight: "0.28em",
              }}
            >
              {token.text}
            </span>
          ))}
        </span>
      </PopIn>
    </div>
  </AbsoluteFill>
);

/**
 * Key 1 — lower-third captions over a gradient scrim.
 *
 * Each card is its own <Sequence>, which is what makes the pop animation restart
 * for every card. Rendering the "active" card from absolute frame instead would
 * animate once at frame 0 and sit static for the rest of the video.
 *
 * Phrase-grouped, never word-by-word. Max 5 words per line, 2 lines.
 */
export const Captions: React.FC<{ cards: CaptionCard[] }> = ({ cards }) => (
  <>
    {cards.map((card, i) => {
      const from = Math.round(card.startSec * FPS);
      const duration = Math.max(1, Math.round((card.endSec - card.startSec) * FPS));
      return (
        <Sequence key={i} from={from} durationInFrames={duration} layout="none">
          <Card tokens={card.tokens} />
        </Sequence>
      );
    })}
  </>
);
