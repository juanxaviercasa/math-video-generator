---
name: google-flow-studio
description: >-
  Automates end-to-end AI video creation in Google Flow (https://flow.google.com/) using
  Antigravity's internal browser subagent and assembles finished vertical (9:16) or horizontal
  (16:9) videos with HyperFrames, Remotion, Manim, Edge TTS, and FFmpeg. Use when the user
  asks to open Google Flow, sign in to Google Flow, generate Veo clips or frames in the
  browser, combine Google Flow clips with HyperFrames kinetic captions and overlays, or run an
  automated Google Flow video workflow. Do NOT use for headless API-only Vertex/Gemini calls
  when the user explicitly rejects browser automation.
---

# Google Flow Studio

Orchestrates automated video production by pairing **Google Flow** (`https://flow.google.com/`) in Antigravity's internal browser with local **HyperFrames** (HTML/GSAP), **Manim**, **Remotion**, **Edge TTS**, and **FFmpeg** post-production.

---

## When to Use & When NOT to Use

- **Use when:**
  - The user wants to open `https://flow.google.com/` in the internal browser to authenticate or manage projects.
  - Generating AI video clips or start/end frames via the Google Flow web UI (Veo / Imagen / Frames to Video / Ingredients).
  - Building a complete short-form (`9:16`) or long-form (`16:9`) video that combines Google Flow clips with HyperFrames overlays, kinetic subtitles, progress bars, SFX, music, and narration.
- **Do NOT use when:**
  - The user explicitly requests API-only generation via SDK/CLI without browser interaction.
  - The video is purely symbolic math without AI B-roll (use `manim-composer` + `manimce-best-practices` + `guion-retencion`).

---

## Prerequisites & Ecosystem Skills

- **Internal Browser:** Antigravity's built-in `browser` subagent (`Model: "flash"`). Never scrape or bypass Google login, 2FA, or CAPTCHAs via `curl` or scripts.
- **Local Engines (already verified in workspace):** `hyperframes` CLI (`npx hyperframes`), `ffmpeg` / `ffprobe`, `Node.js >= 22`, `.venv/Scripts/python.exe` (`manim`, `edge-tts`).
- **Companion Skills:**
  - Retention scripting: `guion-retencion` (9-part viral structure) + workspace [AGENTS.md](../../../AGENTS.md) (`9:16` safe zones).
  - Composition & motion: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`.
  - Audio & visuals: `zenit-viral-doc` (full Königsberg production blueprint), `sound-effects`, `visual-style`, `ffmpeg`, `manim-composer`, `manimce-best-practices`.

---

## Step-by-Step Production Workflow

### Phase 1: Workspace Initialization & Story Plan

1. Initialize the local output workspace using the CLI helper:
   ```bash
   python .agents/skills/google-flow-studio/scripts/init_flow_project.py --slug "<project-slug>" --aspect "9:16" --title "<Video Title>"
   ```
   Run `--help` first if you need custom directories or scene counts.
2. Write the beat sheet / script (use `guion-retencion` for Reels/Shorts/TikTok) and define each shot in `storyboard.json` before touching Google Flow credits.
3. For prompt crafting rules (continuity locks, camera cues, avoid-morphing rules), read [Google Flow Prompt Patterns](./references/flow_prompt_patterns.md).

### Phase 2: Google Flow Browser Authentication (Internal Browser)

1. Invoke the `browser` subagent (`Model: "flash"`) to navigate to `https://flow.google.com/`.
2. **Auth Gate Rule:** If Google Sign-In, 2FA, terms acceptance, or any verification challenge appears:
   - Leave the `browser` subagent idle (do **not** kill it).
   - Tell the user clearly that Google Flow is open in the internal browser pane and ask them to complete their login there.
   - Once the user confirms, resume the **exact same** `browser` subagent via `send_message` using its `conversationId` so the authenticated session is preserved.

### Phase 3: Automated Scene Generation & Clip Capture

Once authenticated inside `https://flow.google.com/`:
1. **Create or open a project:** Click `+ New project` (or open the target `flow.google.com/project/<id>`).
2. **Lock settings before prompting:**
   - Mode: `Text to Video`, `Frames to Video` (upload first/last keyframes staged in `<Artifact Directory Path>/browser_sandbox/uploads/<file>`), or `Ingredients to Video` for character/product consistency.
   - Aspect Ratio: `9:16` (vertical Reels/Shorts/TikTok) or `16:9` (landscape).
   - Outputs per prompt: default to `x1` while iterating (switch to `x2` only if the user asks for options) to conserve credits.
3. **Generate scene by scene:**
   - Paste one English cinematic prompt from `storyboard.json` into the `¿Qué quieres crear?` / prompt input box and submit.
   - Wait for generation to finish, inspect the preview tile visually via screenshot, and verify motion/subject match before moving to the next scene.
   - Download approved MP4 clips and move/save them into `output/flow-projects/<slug>/clips/` named sequentially (`scene_01.mp4`, `scene_02.mp4`, ...).

### Phase 4: Local Assembly in HyperFrames (or Remotion/Manim)

1. Read [HyperFrames Viral Assembly Recipe](./references/hyperframes_viral_recipe.md) and the installed `hyperframes` skill before authoring `index.html` and `compositions/*.html`.
2. Scaffold the HyperFrames project inside `output/flow-projects/<slug>/hyperframes/`:
   ```bash
   npx hyperframes init . --skip-skills --skill=hyperframes
   ```
3. Generate narration (`edge-tts` or user's chosen TTS), extract timestamps/SRT, add subtle background music + SFX (`pop` / `whoosh` on visual hits) obeying [Sound Design Reference](./references/openmontage_sound_design.md).
4. Enforce `9:16` safe zones ([Short-Form Reference](./references/openmontage_short_form.md) + `AGENTS.md`):
   - Keep critical text, hook cards, checklists, and floating kinetic subtitles inside the central `900x1400` safe area (clear of bottom `320px` caption zone and right `120px` UI buttons).
5. Run the mandatory HyperFrames gates before rendering:
   ```bash
   npx hyperframes check --json
   npx hyperframes snapshot --review
   ```
6. Open live preview (`npx hyperframes preview --background`) so the user can inspect or tweak in the HyperFrames desktop app, then render final MP4 (`npx hyperframes render --quality high --output ../final_9x16.mp4`) upon approval or in autonomous mode.

---

## Verification Checklist

- [ ] `https://flow.google.com/` opened and authenticated cleanly in the internal browser without bypassing any security gate.
- [ ] All generated clips saved in `output/flow-projects/<slug>/clips/` and verified non-empty with `ffprobe`.
- [ ] `npx hyperframes check --json` passes with zero errors.
- [ ] `npx hyperframes snapshot --review` visually inspected: zero clipped subtitles, zero safe-zone collisions, audio loudness around `-14 LUFS`.
- [ ] Final MP4 exists, plays audio+video cleanly, and matches requested aspect ratio.

---

## Common Pitfalls & Troubleshooting

1. **Killing the `browser` subagent during login:** Always keep the paused `browser` subagent alive and resume it with `send_message` after the user logs in, otherwise the session is lost.
2. **Local file paths passed to `browser` subagent for upload:** Copy reference frames into `<Artifact Directory Path>/browser_sandbox/uploads/<filename>` and pass only `<filename>` to the subagent.
3. **Inconsistent characters/subjects across Flow clips:** Use `Frames to Video` (pinning start/end frame) or `Ingredients to Video`, and repeat identical subject/wardrobe/lighting anchors in every prompt.
4. **Overlapping captions or clipped bottom UI on TikTok/Reels:** Keep floating kinetic subtitles (`2-3` words per beat) above `y = 1480px` (on `1080x1920`) and away from the right `120px` column.

---

## Reference Documentation

- [Zénit Königsberg Model Blueprint (Production Gold Standard)](./references/zenit_konigsberg_blueprint.md)
- [Google Flow Prompt Patterns](./references/flow_prompt_patterns.md)
- [HyperFrames Viral Assembly Recipe](./references/hyperframes_viral_recipe.md)
- [Short-Form Safe Zones & Specs (OpenMontage)](./references/openmontage_short_form.md)
- [Sound Design & Mixing Guide (OpenMontage)](./references/openmontage_sound_design.md)
- [Video Reference Analyst Protocol (OpenMontage)](./references/openmontage_video_reference_analyst.md)
