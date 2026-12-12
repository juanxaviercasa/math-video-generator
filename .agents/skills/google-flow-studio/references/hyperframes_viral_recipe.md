# HyperFrames Viral Assembly Recipe (9:16)

Use this recipe to turn raw Google Flow clips into high-retention vertical videos (`1080x1920`, `30 fps`) in HyperFrames, matching the visual grammar of top-performing educational and commercial Reels/Shorts.

## 1. Visual System Building Blocks

Combine these modular HTML/GSAP layers inside HyperFrames (`data-track-kind="graphics"` and `data-track-kind="captions"`):

1. **Hook Card + Category Pill (0.0s - 2.5s):**
   - High-contrast rounded card (e.g. deep navy `#0D1B2A` with crisp white border/shadow) + top bright pill (`#FFD426` yellow with dark bold text, e.g. `ANTES Y DESPUES · PELUQUERIA CANINA`).
   - Animate in with crisp GSAP overshoot (`back.out(1.4)`), exit cleanly before the main visual beat.
2. **Top Continuous Progress Bar (0.0s -> end):**
   - Compact `6px-8px` full-width bar near top safe edge (`y ~ 90px-120px`, inside top safe zone) scaling `scaleX` linearly from `0` to `1` across total root `data-duration` in `#FFD426`.
3. **Tilted Credibility Stamp (optional beat accent):**
   - Bold red badge (`#E63946`, `-4deg` tilt, uppercase tracking) popping in with a `pop` SFX (`"100% PACIENCIA · SIN ESTRES"`).
4. **Progressive Checklist (middle beats):**
   - Step-by-step glass/dark pill list where each item ticks (`✓`) and highlights in sync with the corresponding Google Flow clip change.
5. **Floating Kinetic Subtitles (no background box):**
   - 2-3 words per beat, bold sans-serif (`>= 52px` on `1080x1920`), pure white `#FFFFFF` with strong drop shadow (`0 4px 14px rgba(0,0,0,0.85)`), highlighting the power word in yellow `#FFD426`.
   - Position in the lower-middle safe zone (`y ~ 1320px-1450px`, NEVER below `1580px` where TikTok/Reels captions live).
6. **Reveal Card + Interactive CTA (final 2-4s):**
   - Bold reveal header (`"¡QUEDO IRRECONOCIBLE!"`) + comment/engagement trigger (`"COMENTA DEL 1 AL 10 👇"`).

## 2. Audio & Pacing Rules

- **Cut cadence:** Change visual shot or add a graphic hit every `1.5s - 3.0s`.
- **Video tracks:** Keep `<video>` muted (`muted`) unless keeping original ambient sound (`data-has-audio="true"`).
- **Audio layers (`<audio id="...">`):**
  - Voiceover (`edge-tts` or selected TTS) normalized near `-14 LUFS`.
  - Background music bed ducked low (`-24 dB` to `-20 dB` under voice).
  - Subtle SFX (`pop` on badges/checkmarks, `whoosh` on transitions) at `-12 dB` to `-10 dB`.

## 3. Safe Zones (`1080x1920`)

- **Top margin:** keep key badges below `y = 120px` (or `210px` if targeting Instagram Reels cover safety).
- **Bottom margin:** keep all subtitles and CTAs above `y = 1600px` (bottom `320px` reserved for platform UI).
- **Right margin:** keep interactive/checklist elements inside `x <= 960px` (right `120px` reserved for like/comment/share buttons).
- **Math/STEM Mode:** When mixing math formulas or Manim renders, follow [AGENTS.md](../../../../AGENTS.md) typography and brand-at-outro-only rules.
