"""Shared HyperFrames builder helpers: zero top progress bar, Veo/illustrated bg, lower captions inside card_ded."""

from __future__ import annotations

import html
import re


SHARED_EMOTION_WORDS = {
    "SUEÑO", "CABELLO", "BURLAN", "SONRIÓ", "CAFÉ", "CHISTE", "SONRISA",
    "PANTUFLAS", "FIESTA", "ZAPATOS", "MEDIAS", "CONTROL", "ZETA", "PAUSA",
    "RESPIRO", "CEREBRO", "FERIA", "SOPA", "BROMA", "CHISPA", "VALIENTE",
    "NINJA", "MELODÍA", "REBELDES", "GOLAZO", "LIBERTAD", "ALEGRÍA",
    "SIEMPRE", "NUNCA", "JAMÁS", "SECRETO", "TRAMPA", "PRUEBA", "INFINITO",
    "PRIMOS", "PAR", "IMPAR", "INVERSA", "COMPUESTA", "GRAFOS", "SIMETRÍA",
    "EXACTO", "RESIDUO", "CICLO", "MILLÓN", "CIEGO", "PERUANO", "EUCLIDES",
    "GAUSS", "EULER", "GALOIS", "PERELMAN", "PASCAL", "POINCARÉ", "MIDY",
}


def style_caption_html(
    text: str,
    highlight_words: set[str],
    prefix_fixes: dict[str, str] | None = None,
) -> str:
    stripped = text.strip()
    if prefix_fixes:
        for pref, repl in prefix_fixes.items():
            if stripped.startswith(pref):
                stripped = repl + stripped[len(pref) :]
                break
    merged_words = highlight_words | SHARED_EMOTION_WORDS
    tokens = stripped.split()
    rendered: list[str] = []
    for tok in tokens:
        clean = re.sub(r"[^A-ZÁÉÍÓÚÜÑ0-9]", "", tok.upper())
        safe_tok = html.escape(tok)
        if clean in merged_words:
            rendered.append(f'<span class="kw">{safe_tok}</span>')
        else:
            rendered.append(safe_tok)
    return " ".join(rendered)


def build_captions_html(
    captions: list[dict],
    highlight_words: set[str],
    prefix_fixes: dict[str, str] | None = None,
) -> str:
    divs: list[str] = []
    tweens: list[str] = []
    for idx, cap in enumerate(captions):
        st = float(cap["start"])
        en = float(cap["end"])
        if idx + 1 < len(captions):
            next_st = float(captions[idx + 1]["start"])
            if en > next_st - 0.01:
                en = max(st + 0.14, next_st - 0.01)
        dur = max(0.14, round(en - st, 3))
        styled = style_caption_html(cap["text"], highlight_words, prefix_fixes)
        cid = f"cap-{idx:03d}"
        iid = f"cap-in-{idx:03d}"
        extra_cls = " is-dialogue" if cap.get("is_dialogue") else ""
        divs.append(
            f'    <div id="{cid}" class="clip cap-box" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="2">\n'
            f'      <span id="{iid}" class="cap-inner{extra_cls}">{styled}</span>\n'
            f'    </div>'
        )
        tweens.append(
            f'    tl.fromTo("#{iid}", {{ opacity: 0, y: 12, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.09, ease: "back.out(1.4)" }}, {st:.3f});'
        )

    divs_str = "\n".join(divs)
    tweens_str = "\n".join(tweens)

    return f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
      font-family: "Montserrat", "Inter", sans-serif;
    }}
    .cap-box {{
      position: absolute;
      top: 1295px;
      left: 110px;
      width: 820px;
      height: 130px;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      overflow: visible;
    }}
    .cap-inner {{
      display: inline-block;
      font-size: 54px;
      font-weight: 900;
      line-height: 1.12;
      letter-spacing: -0.015em;
      text-transform: uppercase;
      color: #ffffff;
      text-shadow:
        0 4px 18px rgba(0, 0, 0, 0.96),
        0 2px 6px rgba(0, 0, 0, 0.98),
        0 0 24px rgba(6, 13, 26, 0.85);
    }}
    .cap-inner .kw {{
      color: #ffd426;
    }}
    .cap-inner.is-dialogue {{
      color: #fef08a;
      font-style: italic;
    }}
    .cap-inner.is-dialogue .kw {{
      color: #38bdf8;
    }}
  </style>

  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{divs_str}
  </div>

  <script>
    const tl = gsap.timeline({{ paused: true }});
{tweens_str}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def build_veo_index_html(
    total_dur: float,
    bg_video_tags: str,
    manim_webm_src: str,
    audio_tags: str,
) -> str:
    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }}
      html,
      body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #060d1a;
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #060d1a;
      }}
      .bg-video {{
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        object-fit: cover;
        z-index: 1;
      }}
      #scrim {{
        position: absolute;
        inset: 0;
        z-index: 2;
        pointer-events: none;
        background: linear-gradient(
          180deg,
          rgba(5, 8, 20, 0.72) 0%,
          rgba(5, 8, 20, 0.30) 24%,
          rgba(5, 8, 20, 0.28) 62%,
          rgba(5, 8, 20, 0.78) 100%
        );
      }}
      .manim-full {{
        position: absolute;
        top: 0;
        left: 0;
        width: 1080px;
        height: 1920px;
        object-fit: contain;
        z-index: 10;
        pointer-events: none;
      }}
      .captions-layer {{
        position: absolute;
        inset: 0;
        z-index: 20;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total_dur:.2f}"
      data-width="1080"
      data-height="1920"
    >
      <!-- Google Flow Veo 9:16 AI Background Clips (Track 0) -->
{bg_video_tags}

      <!-- Subtle Legibility Gradient Scrim -->
      <div id="scrim" class="clip" data-start="0" data-duration="{total_dur:.2f}" data-track-index="0"></div>

      <!-- Full 1080x1920 Transparent Zénit Manim Lesson Overlay (Track 1) -->
      <video id="manim-full" class="clip manim-full" src="{manim_webm_src}" muted data-start="0" data-duration="{total_dur:.2f}" data-track-index="1"></video>

      <!-- Kinetic Captions Lower Strip inside card_ded (Track 2) -->
      <div
        id="captions"
        class="captions-layer"
        data-composition-id="captions"
        data-composition-src="compositions/captions.html"
        data-start="0"
        data-duration="{total_dur:.2f}"
        data-track-index="2"
        data-track-kind="captions"
        data-width="1080"
        data-height="1920"
      ></div>

      <!-- Voiceover, BGM, and Exact-Duration SFX Audio (Tracks 3-5) -->
{audio_tags}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def utt(seg: dict, idx: int, frac: float = 0.0) -> float:
    """Return exact start timestamp of utterance idx inside a segment, or proportional fallback."""
    utts = seg.get("utterances") or []
    if 0 <= idx < len(utts):
        return float(utts[idx]["start"])
    st = float(seg["start"])
    en = float(seg["end"])
    return round(st + (en - st) * frac, 3)


def build_cuts_slots(cuts: list[tuple[float, str, float]], total_dur: float) -> list[dict]:
    """Convert ordered (start, src, media_start) cut markers into contiguous bg_slots."""
    slots: list[dict] = []
    for idx, (st, src, mstart) in enumerate(cuts):
        en = cuts[idx + 1][0] if idx + 1 < len(cuts) else total_dur
        if en - st < 0.25:
            continue
        slots.append({"src": src, "start": round(st, 3), "end": round(en, 3), "media_start": mstart})
    return slots


def build_fx_html(flash_times: list[float]) -> str:
    """Subtle editorial golden/cyan transition glint overlay for major mini-doc pivots."""
    flash_divs: list[str] = []
    flash_tweens: list[str] = []
    for i, ft in enumerate(flash_times):
        flash_divs.append(
            f'    <div id="fx-fl-{i:02d}" class="clip fx-flash" data-start="{ft:.3f}" data-duration="0.28" data-track-index="6">'
            f'<div id="fx-fl-in-{i:02d}" class="fx-flash-in"></div></div>'
        )
        flash_tweens.append(
            f'    tl.fromTo("#fx-fl-in-{i:02d}", {{ opacity: 0.22 }}, {{ opacity: 0, duration: 0.26, ease: "power2.out" }}, {ft:.3f});'
        )
    return f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
      pointer-events: none;
    }}
    .fx-flash {{
      position: absolute;
      inset: 0;
    }}
    .fx-flash-in {{
      position: absolute;
      inset: 0;
      background: radial-gradient(circle at 50% 42%, rgba(255, 226, 120, 0.55), rgba(56, 189, 248, 0.12) 60%, transparent 100%);
      opacity: 0;
    }}
  </style>
  <div id="root" data-composition-id="fx" data-width="1080" data-height="1920">
{chr(10).join(flash_divs)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(flash_tweens)}
    window.__timelines["fx"] = tl;
  </script>
</template>
"""


def build_minidoc_index_html(
    total_dur: float,
    bg_video_tags: str,
    manim_webm_src: str,
    audio_tags: str,
) -> str:
    """Root HyperFrames composition with fast cinema cuts, editorial FX glints, Manim overlay, and floating captions."""
    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #050814; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #050814; }}
      .bg-video {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; }}
      #scrim {{
        position: absolute; inset: 0; z-index: 2; pointer-events: none;
        background: linear-gradient(180deg, rgba(5,8,20,0.68) 0%, rgba(5,8,20,0.22) 22%, rgba(5,8,20,0.24) 64%, rgba(5,8,20,0.82) 100%);
      }}
      .manim-full {{ position: absolute; top: 0; left: 0; width: 1080px; height: 1920px; object-fit: contain; z-index: 10; pointer-events: none; }}
      .fx-layer {{ position: absolute; inset: 0; z-index: 15; pointer-events: none; }}
      .captions-layer {{ position: absolute; inset: 0; z-index: 20; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.2f}" data-width="1080" data-height="1920">
{bg_video_tags}
      <div id="scrim" class="clip" data-start="0" data-duration="{total_dur:.2f}" data-track-index="0"></div>
      <video id="manim-full" class="clip manim-full" src="{manim_webm_src}" muted data-start="0" data-duration="{total_dur:.2f}" data-track-index="1"></video>
      <div id="fx" class="fx-layer" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{total_dur:.2f}" data-track-index="6" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="captions" class="captions-layer" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{total_dur:.2f}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>
{audio_tags}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def build_bg_timeline_tags(slots: list[dict], clip_len: float = 7.85) -> str:
    """Build contiguous Track-0 <video> tags, auto-chopping spans longer than clip_len into dynamic cuts."""
    tags: list[str] = []
    idx = 1
    for slot in slots:
        st = float(slot["start"])
        en = float(slot["end"])
        src = slot["src"]
        media_start = float(slot.get("media_start", 0.0))
        rate = float(slot.get("rate", 1.0))
        cursor = st
        part = 0
        while cursor < en - 0.02:
            rem = en - cursor
            max_play = (clip_len - media_start) / max(rate, 0.35)
            seg_dur = min(rem, max(2.2, max_play))
            if rem - seg_dur < 0.8:
                seg_dur = rem
            # Never exceed available source length by tuning playback rate cleanly
            avail = max(1.0, clip_len - media_start)
            needed_src = seg_dur * rate
            eff_rate = rate
            if needed_src > avail:
                eff_rate = max(0.55, avail / max(seg_dur, 0.5))
            attrs = [
                f'id="bg-{idx:02d}"',
                'class="clip bg-video"',
                f'src="{src}"',
                "muted",
                f'data-start="{cursor:.3f}"',
                f'data-duration="{seg_dur:.3f}"',
            ]
            if media_start > 0.01:
                attrs.append(f'data-media-start="{media_start:.2f}"')
            if abs(eff_rate - 1.0) > 0.02:
                attrs.append(f'data-playback-rate="{eff_rate:.2f}"')
            attrs.append('data-track-index="0"')
            tags.append("      <video " + " ".join(attrs) + "></video>")
            cursor += seg_dur
            media_start = 1.2 if part % 2 == 0 else 0.0
            part += 1
            idx += 1
    return "\n".join(tags)


SFX_DURATIONS = {
    "achievement.mp3": 1.500,
    "badge.mp3": 1.203,
    "check.mp3": 0.250,
    "snap.mp3": 0.149,
    "swipe.mp3": 0.686,
    "warning.mp3": 1.064,
}


def build_standard_audio_tags(total_dur: float, sfx_cues: list[dict]) -> str:
    """Build Track 3 narration, Track 4 emotional BGM, and Track 5 SFX tags."""
    lines = [
        f'      <audio id="voice-main" class="clip" src="assets/audio/narration_master.mp3" data-start="0" data-duration="{total_dur:.2f}" data-volume="1.0" data-track-index="3"></audio>',
        f'      <audio id="bgm-main" class="clip" src="assets/audio/bgm_warm_minimal.mp3" data-start="0" data-duration="{total_dur:.2f}" data-volume="0.21" data-fade-in="0.8" data-fade-out="1.6" data-track-index="4"></audio>',
    ]
    for i, cue in enumerate(sfx_cues):
        sfx_name = cue["file"]
        dur = SFX_DURATIONS[sfx_name]
        st = float(cue["start"])
        vol = float(cue.get("volume", 0.34))
        if st + dur > total_dur - 0.05:
            continue
        lines.append(
            f'      <audio id="sfx-{i:02d}" class="clip" src="assets/sfx/{sfx_name}" data-start="{st:.3f}" data-duration="{dur:.3f}" data-volume="{vol:.2f}" data-track-index="5"></audio>'
        )
    return "\n".join(lines)

