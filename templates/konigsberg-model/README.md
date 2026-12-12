# Modelo de Referencia: Los 7 Puentes de Königsberg (`9:16`)

Esta carpeta contiene los archivos fuente exactos del proyecto piloto aprobado **[siete-puentes-konigsberg](../../output/flow-projects/siete-puentes-konigsberg/)** (`119.40 s`, `1080x1920 @ 30 fps`, `-15.2 LUFS`) para reutilizar su arquitectura en nuevos videos virales de **Zénit Matemática**:

- `storyboard.json` — Estructura de retención de 11 partes (`hook` → `cta`), voces mixtas Edge TTS (`es-MX-JorgeNeural`, `es-ES-ElviraNeural`, `es-ES-AlvaroNeural`), pausas estratégicas y prompts de escenas para Google Flow (`Imagen 2K` + `Veo Fotogramas`).
- `manim_konigsberg.py` — Escena ManimCE transparente (`ZenitFullScene`) sincronizada píxel a píxel sobre el mapa ilustrado desplazado `+9.5%`, con demostración cotidiana ("cuadrado con 2 diagonales vs. la casita en un solo trazo") y reto final engañoso (`Figura A` vs. `Figura B`) antes del cierre `ZÉNIT MATEMÁTICA`.
- `build_hyperframes_project.py` — Ensamblador HyperFrames con micro-cortes (`18` cortes), `apply_music_director` (pista CC0 `pizzicato_curiosity` a `130.4 BPM`, curva `data-automation` de respiración y SFX), subtítulos cinéticos y glints editoriales.

## Uso rápido para un nuevo video
1. Lee la skill `.agents/skills/zenit-viral-doc/SKILL.md`.
2. Copia esta carpeta hacia `output/flow-projects/<nuevo-slug>/` y adapta `storyboard.json`, las ilustraciones en Google Flow (`0 créditos`) y la escena Manim.
3. Ejecuta en orden: `zenit_audio_multi.py` → `manim -qh -t --format=webm` → `build_hyperframes_project.py` → `carve.mjs` → `npx hyperframes check --json` → `npx hyperframes snapshot` → `npx hyperframes render --quality high`.
