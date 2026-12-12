# Zénit Viral Documentary Blueprint (Königsberg Gold Standard)

Reference production specs derived from `output/flow-projects/siete-puentes-konigsberg`:

## 1. Visual Illustration & Animation Strategy
- **Google Flow `Imagen` (`Nano Banana 3`, `9:16`, `2K`, `x1`, `0 créditos`):**
  1. **Hero Historical Map / Setup (`illus_01`)**: Steep oblique aerial map with accurate topology (`7 bridges`, `4 zones`), darker top/bottom vignette, zero baked text. Shift `+9.5%` vertically when locking under Manim `Y ∈ [-1.15, +4.75]`, and inspect a 5%-step coordinate grid (`map_shifted_grid.jpg`) before placing vector pins.
  2. **Dramatic Problem Scene (`illus_02`)**: Traveler confronting a locked/chained bridge or obstacle matching the `super_hook`.
  3. **Historical Protagonist at Correct Age (`illus_03`)**: e.g. 29-year-old Euler in home robe & slippers sketching dots/lines over parchment with steaming tea (`open_loop`).
  4. **Concrete Everyday Desk (`illus_04`)**: Clean dark slate grid paper + mechanical/wooden pencil (`re_hook_2` & `body_3`) leaving center 55% uncluttered for Manim one-stroke demonstrations.
  5. **Modern Real-World Impact (`illus_05`)**: Glowing GPS/flight/internet globe (`body_4` & outro).
- **Google Flow `Video -> Fotogramas` (`Veo 3.1 - Lite`, `720p · 8s`, `9:16`, `x1`):**
  - Use anonymous historical wardrobe/age/action prompts (never celebrity proper names) to prevent content filter rejections.
  - Transcode every 720p 24fps Veo clip to `1080x1920 @ 30fps, g=30, keyint_min=30, -an, -movflags +faststart`.

## 2. Pedagogical Clarity & Interactive Hook Rules
- Use concrete intuitive zone names (`NORTE`, `CENTRO`, `ESTE`, `SUR`) rather than unintroduced letters (`Isla C`, `Isla D`).
- Include a relatable everyday example (`Cuadrado con 2 diagonales = 4 impares -> Imposible` vs `La Casita = 2 impares -> Sí sale completo`) right before the general verdict.
- Make the final CTA a genuine deceptive brain-teaser (`FIGURA A: Ventana de 4 cuadros` — 4 hidden odd T-junctions vs `FIGURA B: Escudo hexagonal con X` — 0 odd vertices) so viewers must apply the odd-degree rule to answer `A o B`.

## 3. Phonetic Audio + Adaptive Music Director
- Run `scripts/viral-shorts/zenit_audio_multi.py` (`TTS_PRONUNCIATIONS` rewrites `"Leonhard Euler"` -> `"Léonard Óiler"` only for `edge-tts`, preserving `"Leonhard Euler"` in captions; pair `es-ES-AlvaroNeural` for European/proper-noun clarity).
- Run `scripts/viral-shorts/zenit_music_director.py` (selects lively CC0 tracks such as `pizzicato_curiosity` `130.4 BPM`, only `9%` mid-band clash; builds `data-automation` ducking & pause swells; installs active `riser_2s.mp3` on Track `7`).
- Run HyperFrames `carve.mjs --comp index.html --strength 0.40` to carve out `250 Hz / 1.6 kHz / 2.5 kHz` vocal frequencies while preserving the `volume` lane (`-15.2 LUFS`, `LRA ~2.5 LU`, `max_volume <= -1.0 dB`).
