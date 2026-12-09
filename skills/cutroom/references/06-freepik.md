# Freepik assets

Used when a planned scene needs an image, icon or short video clip that does
not exist in `01_input/` or `03_assets/`.

## Setup

`FREEPIK_API_KEY` in `.env` at the project root. Requests authenticate with an
`x-freepik-api-key` header against `api.freepik.com`. Docs: `docs.freepik.com`.

API access bills separately from a consumer Freepik subscription — a
Premium plan does not by itself grant API credits. Check the API dashboard
before assuming calls are free.

## Rules

1. **Only what the plan names.** Never generate speculatively. Every call
   costs credits.
2. **Check first.** Look in `03_assets/` for an existing file before calling.
3. **Cache everything.** Write results to `03_assets/generated/` with a
   `<slug>.json` sidecar recording the prompt, model and timestamp, so a
   re-run reuses instead of regenerating.
4. **Prompt from the brand.** Include the brand's primary color and a plain
   description of the style. Keep prompts short and literal.
5. **Prefer stock over generation** for ordinary objects — the stock content
   endpoints are cheaper and more predictable than generating a laptop.
6. **Never generate a real person, a real logo or a branded UI.** Use the
   actual logo file from `03_assets/brand/`, or a screen recording.
7. **Treat output as graphics**, not footage. See `09-color-match.md`.

## Failure handling

If a call fails or the key is missing, do not silently drop the scene. Tell the
user which beats are missing assets and offer: supply the file manually, swap
the scene for a text-based one, or fix the key.
