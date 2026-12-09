import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { anim, EASE, lerp, ms, readingMs } from "./motion";

export type Token = { text: string; accent?: boolean };

/** One caption card, timed from the transcript rather than guessed. */
export type Phrase = {
  startMs: number;
  endMs: number;
  tokens: Token[];
  /** per-phrase override; otherwise the scene's mode is used */
  mode?: "standard" | "assembled";
  rows?: Row[];
};

export type Row = {
  tokens: Token[];
  align?: "left" | "center" | "right";
  scale?: number;
  offset?: number;
};

export type CaptionStyle = {
  body: string;
  accentFamily: string;
  accentColor: string;
  textColor: string;
  size: number;
  /** fraction of frame height where the caption block sits */
  baseline: number;
  /** fraction of frame width kept clear on each side */
  sideSafe: number;
};

const Scrim: React.FC<{ from: number }> = ({ from }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      right: 0,
      top: `${from * 100}%`,
      bottom: 0,
      background: "linear-gradient(to bottom, rgba(0,0,0,0) 0%, rgba(0,0,0,0.55) 100%)",
      backdropFilter: "blur(10px)",
      WebkitMaskImage: "linear-gradient(to bottom, rgba(0,0,0,0) 0%, rgba(0,0,0,1) 45%)",
    }}
  />
);

const Word: React.FC<{ t: Token; s: CaptionStyle; size: number }> = ({ t, s, size }) => (
  <span
    style={{
      fontFamily: t.accent ? s.accentFamily : s.body,
      fontWeight: t.accent ? 400 : 600,
      fontStyle: t.accent ? "italic" : "normal",
      color: t.accent ? s.accentColor : s.textColor,
      fontSize: size,
      lineHeight: 1.12,
      letterSpacing: "-0.01em",
      marginRight: "0.26em",
      whiteSpace: "nowrap",
    }}
  >
    {t.text}
  </span>
);

const Card: React.FC<{ p: Phrase; s: CaptionStyle; mode: "standard" | "assembled" }> = ({ p, s, mode }) => {
  const frame = useCurrentFrame();
  const enter = anim(frame, { at: 0, dur: 280, ease: EASE.out });
  const rows: Row[] =
    mode === "assembled" && p.rows ? p.rows : [{ tokens: p.tokens, align: "center" }];

  return (
    <AbsoluteFill>
      <Scrim from={0.66} />
      <div
        style={{
          position: "absolute",
          left: `${s.sideSafe * 100}%`,
          right: `${s.sideSafe * 100}%`,
          top: `${s.baseline * 100}%`,
          transform: `translateY(-50%) translateY(${lerp(14, 0, enter).toFixed(2)}px)`,
          opacity: enter,
          filter: `blur(${lerp(6, 0, enter).toFixed(2)}px)`,
          display: "flex",
          flexDirection: "column",
          gap: "0.1em",
        }}
      >
        {rows.map((r, i) => (
          <div
            key={i}
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent:
                r.align === "left" ? "flex-start" : r.align === "right" ? "flex-end" : "center",
              transform: r.offset ? `translateX(${r.offset * 100}%)` : undefined,
            }}
          >
            {r.tokens.map((t, j) => (
              <Word key={j} t={t} s={s} size={s.size * (r.scale ?? 1)} />
            ))}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/**
 * Captions, synchronised to the transcript.
 *
 * `standard` is the default and suits most educational and product work: a
 * cleanly set block with the emphasised word carrying the accent.
 * `assembled` is the irregular style - striking, slower to read, and for
 * selected scenes only.
 *
 * Each phrase is its own Sequence, which is what makes the entrance restart
 * per card. Reading time is checked against the phrase length, so a card that
 * is on screen too briefly to read is reported rather than shipped.
 */
export const Captions: React.FC<{
  phrases: Phrase[];
  style: CaptionStyle;
  mode?: "standard" | "assembled";
  fps?: number;
}> = ({ phrases, style, mode = "standard", fps = 30 }) => (
  <>
    {phrases.map((p, i) => {
      const from = Math.round((p.startMs / 1000) * fps);
      const dur = Math.max(1, Math.round(((p.endMs - p.startMs) / 1000) * fps));
      return (
        <Sequence key={i} from={from} durationInFrames={dur} layout="none">
          <Card p={p} s={style} mode={p.mode ?? mode} />
        </Sequence>
      );
    })}
  </>
);

/** Phrases that are on screen for less time than they take to read. */
export const tooFastToRead = (phrases: Phrase[]): { index: number; needMs: number; haveMs: number }[] =>
  phrases
    .map((p, index) => {
      const text = p.tokens.map((t) => t.text).join(" ");
      return { index, needMs: readingMs(text), haveMs: p.endMs - p.startMs };
    })
    .filter((r) => r.haveMs < r.needMs * 0.75);

/** Split a line into at most two rows of five words, the way the rulebook asks. */
export const layoutTokens = (tokens: Token[]): Row[] => {
  if (tokens.length <= 5) return [{ tokens, align: "center" }];
  const half = Math.ceil(tokens.length / 2);
  return [
    { tokens: tokens.slice(0, half), align: "center" },
    { tokens: tokens.slice(half), align: "center" },
  ];
};
