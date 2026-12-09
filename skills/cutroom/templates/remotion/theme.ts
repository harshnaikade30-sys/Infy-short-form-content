/**
 * Brand + format tokens for the video-edit skill.
 * Values come from style/brands/<id>.json — never hardcode a colour here.
 */
// The skill copies the chosen brand file from style/brands/<id>.json to
// ./brand.json inside the Remotion project during setup. Do not point this at
// the repo with a relative path — it breaks as soon as the project moves.
import brandJson from "./brand.json";

export type Brand = typeof brandJson;
export const brand: Brand = brandJson;

export const FORMATS = {
  vertical: {
    width: 1080, height: 1920,
    safe: { top: 0.14, bottom: 0.22, x: 0.06 },
    captionBaseline: 0.76,
    captionSize: 64, hookSize: 96, fullScreenSize: 110,
  },
  landscape: {
    width: 1920, height: 1080,
    safe: { top: 0.06, bottom: 0.1, x: 0.06 },
    captionBaseline: 0.82,
    captionSize: 46, hookSize: 76, fullScreenSize: 92,
  },
  square: {
    width: 1080, height: 1080,
    safe: { top: 0.08, bottom: 0.12, x: 0.06 },
    captionBaseline: 0.79,
    captionSize: 54, hookSize: 84, fullScreenSize: 96,
  },
} as const;

export type FormatName = keyof typeof FORMATS;

/** Change this one line per project, or read it from project.json at build time. */
export const FORMAT: FormatName = "vertical";
export const fmt = FORMATS[FORMAT];
export const FPS = 30;

export const ms = (milliseconds: number) => Math.round((milliseconds / 1000) * FPS);

/** Shared ease-out. Everything that enters uses this — nothing linear, nothing bouncy. */
export const EASE_OUT = [0.22, 1, 0.36, 1] as const;
export const EASE_IN = [0.4, 0, 1, 1] as const;

export const safeBox = () => ({
  position: "absolute" as const,
  left: fmt.width * fmt.safe.x,
  right: fmt.width * fmt.safe.x,
  top: fmt.height * fmt.safe.top,
  bottom: fmt.height * fmt.safe.bottom,
});
