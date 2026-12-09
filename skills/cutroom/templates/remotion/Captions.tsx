import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { brand, fmt, FPS } from "./theme";
import { PopIn } from "./PopIn";

export type CaptionToken = { text: string; accent?: boolean };

/**
 * A row of the assembled caption. Captions are composed, not flowed: the accent
 * words are placed first and the body words are fitted into the gaps around
 * them, which is what produces the irregular arrangement the style depends on.
 *
 * `align` and `scale` are how you make that irregularity — vary them row to
 * row. A stack of centred rows at scale 1 is the thing this is meant to avoid.
 */
export type CaptionRow = {
  tokens: CaptionToken[];
  align?: "left" | "center" | "right";
  /** Relative to the format's caption size. Accent rows often sit at 1.15-1.3. */
  scale?: number;
  /** Nudge horizontally, as a fraction of the caption box width. */
  offset?: number;
};

export type CaptionCard = {
  startSec: number;
  endSec: number;
  /** Preferred: assembled rows. */
  rows?: CaptionRow[];
  /** Fallback: a flat token list, laid out as a single centred row. */
  tokens?: CaptionToken[];
};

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

const Token: React.FC<{ token: CaptionToken; size: number }> = ({ token, size }) => (
  <span
    style={{
      fontFamily: token.accent ? brand.type.families.accent : brand.type.families.body,
      fontWeight: token.accent ? brand.type.weights.regular : brand.type.weights.semibold,
      fontStyle: token.accent ? "italic" : "normal",
      color: token.accent ? brand.color.primary : brand.color.text.onDark,
      fontSize: size,
      lineHeight: 1.1,
      letterSpacing: "-0.01em",
      marginRight: "0.26em",
      whiteSpace: "nowrap",
    }}
  >
    {token.text}
  </span>
);

const Card: React.FC<{ rows: CaptionRow[] }> = ({ rows }) => (
  <AbsoluteFill>
    <Scrim />
    <div
      style={{
        position: "absolute",
        left: fmt.width * fmt.safe.x,
        right: fmt.width * fmt.safe.x,
        top: fmt.height * fmt.captionBaseline,
        transform: "translateY(-50%)",
        display: "flex",
        flexDirection: "column",
        gap: "0.12em",
      }}
    >
      {rows.map((row, i) => (
        <PopIn key={i} delayMs={i * 60}>
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent:
                row.align === "left" ? "flex-start"
                  : row.align === "right" ? "flex-end"
                    : "center",
              transform: row.offset ? `translateX(${row.offset * 100}%)` : undefined,
            }}
          >
            {row.tokens.map((token, j) => (
              <Token key={j} token={token} size={fmt.captionSize * (row.scale ?? 1)} />
            ))}
          </div>
        </PopIn>
      ))}
    </div>
  </AbsoluteFill>
);

/**
 * Key 1 — lower-third captions over a gradient scrim.
 *
 * Each card is its own <Sequence>, which is what makes the pop animation
 * restart per card. Rendering the "active" card from absolute frame instead
 * would animate once at frame 0 and sit static for the rest of the video.
 *
 * Phrase-grouped, never word-by-word. Max 5 words per row, max 2 rows.
 */
export const Captions: React.FC<{ cards: CaptionCard[] }> = ({ cards }) => (
  <>
    {cards.map((card, i) => {
      const from = Math.round(card.startSec * FPS);
      const duration = Math.max(1, Math.round((card.endSec - card.startSec) * FPS));
      const rows: CaptionRow[] =
        card.rows ?? (card.tokens ? [{ tokens: card.tokens, align: "center" }] : []);
      if (rows.length === 0) return null;
      return (
        <Sequence key={i} from={from} durationInFrames={duration} layout="none">
          <Card rows={rows} />
        </Sequence>
      );
    })}
  </>
);
