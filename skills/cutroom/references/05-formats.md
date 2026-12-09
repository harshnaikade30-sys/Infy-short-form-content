# Formats

**Step 0 of the pipeline is asking which of these to use. Never assume.**

| Format | Resolution | Aspect | Platforms | Typical length |
|---|---|---|---|---|
| `vertical` | 1080 × 1920 | 9:16 | Instagram Reels, YouTube Shorts, TikTok | 15–90s |
| `landscape` | 1920 × 1080 | 16:9 | YouTube, website, embeds | 3–15 min |
| `square` | 1080 × 1080 | 1:1 | LinkedIn, feed posts | 30–120s |

All at 30fps unless the source is 60fps and the user wants it kept.

## Safe areas

Keep every meaningful element inside these margins. The numbers are generous on
purpose — platform chrome moves.

| Format | Top | Bottom | Left / Right |
|---|---|---|---|
| vertical | 14% | 22% | 6% |
| landscape | 6% | 10% | 6% |
| square | 8% | 12% | 6% |

Vertical's bottom margin is large because the caption bar, account name and
action rail all live there. A caption that looks perfect in the render can be
covered by the UI in the app.

## Caption baselines

Measured from the top of the frame: vertical 76%, landscape 82%, square 79%.

## Export

H.264 High profile, 2-pass VBR, closed GOP, BT.709, AAC 48kHz stereo.

| Format | Target bitrate | Max |
|---|---|---|
| vertical | 12 Mbps | 16 Mbps |
| square | 12 Mbps | 16 Mbps |
| landscape | 16 Mbps | 24 Mbps |

Audio normalised to −14 LUFS integrated, true peak −1 dBTP.

## Reframing between formats

A 16:9 edit does not become a 9:16 edit by cropping. Scene layouts differ:
side-by-side comparisons must stack vertically, listicles run as a column
rather than a row. If the user wants both, build the plan once and the
compositions twice.
