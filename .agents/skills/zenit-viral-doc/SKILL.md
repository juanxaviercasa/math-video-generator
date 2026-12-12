---
name: zenit-viral-doc
description: >-
  End-to-end production pipeline for viral 9:16 Spanish mathematical & scientific mini-documentaries
  ("Zénit Matemática" / "Zénit Ciencia") modeled on the Königsberg reference architecture.
  Combines 9-to-11-part viral retention scripting, Google Flow 2K Imagen illustrations (0 credits)
  and Veo Frames-to-Video animation, pixel-locked ManimCE overlays with everyday finger-trace
  intuition and deceptive A/B comment challenges, phonetic Edge TTS pronunciation fixes, automated
  CC0 rhythmic music selection with spectral voice carving, and HyperFrames high-quality rendering.
  Use when creating, upgrading, or cloning viral math/science Shorts, Reels, or TikToks using
  Google Flow, Manim, and HyperFrames.
---

# Zénit Viral Math Mini-Doc Pipeline (Modelo Königsberg)

Produces vertical `1080x1920 @ 30 fps` mini-documentaries following the verified architecture of `siete-puentes-konigsberg` and [AGENTS.md](../../../AGENTS.md).

---

## Core Architecture (8 Mandatory Pillars)

1. **Retention Narrative (9–11 Parts, Curiosity-First):**
   - Never start with textbook definitions or channel branding.
   - `hook` (0–10s): Immediate tangible visual puzzle or contradiction on screen.
   - `super_hook`: Escalate stakes & failed human attempts.
   - `open_loop`: Introduce the protagonist at the **exact historical age** (`e.g. Euler at 29`, `Gauss at 24`, `Galois at 17–20`).
   - `body_1` + `actor_scene`: Visual abstraction + direct 1st-person historical dialogue (`is_dialogue: true`, unobstructed face).
   - `re_hook_1` + `body_2`: Core simple principle (`e.g. Entrada + Salida = Par`).
   - `re_hook_2` + `body_3`: **Concrete everyday intuition** (*"prueba con lápiz y papel sin levantar la punta"*) comparing an impossible case (`Cuadrado + 2 diagonales`) vs a solvable one (`La Casita`).
   - `body_4` (optional verdict/impact): Connect the theorem back to the opening puzzle and modern world (`GPS`, vuelos, internet, criptografía).
   - `cta`: **Deceptive brain-teaser challenge (`A` vs `B`)** where the simple-looking option fails (`4 impares`) and the intimidating option succeeds (`0` or `2 impares`), followed strictly in the **last 3.5 s** by the rotating `ZÉNIT MATEMÁTICA` outro.

2. **Bespoke Visual Illustrations First (Google Flow `Imagen` `2K`, `9:16`, `x1`, `0 créditos`):**
   - Never rely solely on bare vector rectangles over generic stock loops.
   - Generate scene-specific 9:16 illustrations via `google-flow-studio`:
     - Historical aerial maps / study scenes / blocked path / dark drafting desk + pencil / modern network globe.
     - Zero AI-baked text (`no text, no letters, no numbers, no watermarks`), leaving dark margins in the top `25%` and bottom `25%`.
   - For maps/diagrams that need pixel-locked Manim animations (`illus_01_map_lock.mp4`):
     - Shift the map vertically (`~+9.5%`) so all active geometry lands inside Manim's open center window `Y ∈ [-1.15, +4.75]`.
     - Render a normalized coordinate grid overlay (`map_shifted_grid.jpg`) and measure exact Manim coords (`mx = (fx - 0.5)*9.0`, `my = (0.5 - fy)*16.0`) visually before coding Manim.
   - Animate hero historical beats via **Google Flow `Video -> Fotogramas` (`Veo 3.1 - Lite`, `720p`, `9:16`, `x1`)** using anonymized age/wardrobe prompts (avoid historical celebrity names in Veo prompts to prevent policy filters), then transcode to `1080x1920 @ 30fps, g=30, -an`.
   - Generate `wide` and `close` Ken Burns clips (`zoompan`) from every still illustration for micro-cuts (`1.8s–3.5s`).

3. **Spanish Pronunciation & Strategic Absorption Pauses (`zenit_audio_multi.py`):**
   - Synthesize block-by-block with `edge-tts` (`es-MX-JorgeNeural`, `es-ES-AlvaroNeural`, `es-ES-ElviraNeural`, etc.), `0.55–0.90s` breath pauses between ideas.
   - Apply phonetic mapping (`TTS_PRONUNCIATIONS`, e.g. `Leonhard Euler -> Léonard Óiler`, `Euler -> Óiler`) ONLY to the TTS input while calling `restore_caption_orthography()` so on-screen kinetic captions stay 100% grammatically accurate (`LEONHARD EULER`).

4. **Dynamic CC0 Music + Retention Breathing + Voice Carving (`zenit_music_director.py`):**
   - Select from verified **CC0 1.0 Public Domain** catalog (`assets/bgm_bank/catalog.json`, auto-downloaded from `source_url` if missing) scored by genre fit, BPM, and low mid-band vocal clash (`300–3500 Hz`).
   - Prefer lively rhythmic tracks (`pizzicato_curiosity` `130.4 BPM`, `komiku_discovery`, etc.) normalized to `-16 LUFS`, `highpass=45 Hz`, with seamless `2.5s` `acrossfade` extension if shorter than `total_dur`.
   - Write a per-utterance `data-automation` `volume` curve (`0.68` opening hit, `0.32–0.45` under speech, swelling to `0.50–0.70` during strategic pauses).
   - Add trimmed active SFX (`riser_2s.mp3` trimmed from active swell window `-ss 1.6 -t 2.2` on `data-track-index="7"`, `impact-bass-1.mp3`, `whoosh-short.mp3`, `snap.mp3`, `sparkle.mp3` on `data-track-index="5"`).
   - Run HyperFrames spectral voice carving (`carve.mjs --comp index.html --strength 0.40`) AFTER building `index.html`.

5. **9:16 Safe Zones & Visual Gates (`zenit_manim_base.py`, `zenit_hf_common.py`):**
   - Zero `#hud-pbar` top progress bar.
   - Top header at `Y = 6.68 / 5.42`; compact lower-third deduction ribbon at `Y = -1.72`; kinetic 2–3 word captions at `top: 1295px`.
   - Keep `self.bring_to_front(...)` on degree badges so lines never cover corner numbers.
   - Visually inspect `hyperframes snapshot --at ...` (`contact-sheet.jpg`) AND run `npx hyperframes check --json` before final export.
   - Render sequentially (`npx hyperframes render --quality high --output ... --json`) and verify with `npx hyperframes audio`, `ffmpeg ebur128` (`~ -15 LUFS`), `volumedetect` (`max_volume <= -1.0 dB`), and `ffprobe` (`1080x1920, 30 fps`).

---

## Quick Start Command Sequence

Use [templates/konigsberg-model](../../../templates/konigsberg-model/README.md) as the starting reference:

```powershell
# 1) Copy template files into output/flow-projects/<slug>/
# 2) Edit storyboard.json (9-11 retention beats + tricky A/B CTA)
# 3) Generate 9:16 illustrations in Google Flow (Imagen 2K, 0 credits) & Veo Fotogramas
# 4) Build audio + timestamps
python scripts/viral-shorts/zenit_audio_multi.py output/flow-projects/<slug>

# 5) Render transparent 1080x1920 Manim overlay
.venv/Scripts/manim.exe -qh -t --format=webm output/flow-projects/<slug>/manim_<slug>.py <SceneClass>

# 6) Assemble HyperFrames + dynamic CC0 BGM + SFX + spectral voice carve
python output/flow-projects/<slug>/build_hyperframes_project.py
cd output/flow-projects/<slug>/hyperframes
node "$env:USERPROFILE\.gemini\config\skills\media-use\audio\scripts\carve.mjs" --comp index.html --strength 0.40

# 7) Validate, inspect contact-sheet, render, and audit
npx hyperframes check --json
npx hyperframes snapshot --at "3.5,14.5,36.0,81.0,110.5,117.5"
npx hyperframes render --quality high --output ../exports/<slug>_9x16.mp4 --json
npx hyperframes audio ../exports/<slug>_9x16.mp4 --json
```

---

## Companion Files

- Shared helpers: [zenit_hf_common.py](../../../scripts/viral-shorts/zenit_hf_common.py), [zenit_manim_base.py](../../../scripts/viral-shorts/zenit_manim_base.py), [zenit_audio_multi.py](../../../scripts/viral-shorts/zenit_audio_multi.py), [zenit_music_director.py](../../../scripts/viral-shorts/zenit_music_director.py), [zenit_portadas.py](../../../scripts/viral-shorts/zenit_portadas.py)
- Music catalog: [catalog.json](../../../assets/bgm_bank/catalog.json)
- Reference model: [templates/konigsberg-model/README.md](../../../templates/konigsberg-model/README.md)
- Detailed blueprint: [zenit_konigsberg_blueprint.md](../google-flow-studio/references/zenit_konigsberg_blueprint.md)
