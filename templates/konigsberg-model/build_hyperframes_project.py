#!/usr/bin/env python3
"""Mini-documentary HyperFrames builder for siete-puentes-konigsberg with 5 bespoke illustrations & dynamic music."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parents[2]
sys.path.insert(0, str(ROOT_DIR / "scripts" / "viral-shorts"))

from zenit_hf_common import (  # noqa: E402
    build_bg_timeline_tags,
    build_captions_html,
    build_cuts_slots,
    build_fx_html,
    build_minidoc_index_html,
    utt,
)
from zenit_music_director import apply_music_director  # noqa: E402

TIMELINE_PATH = PROJECT_DIR / "audio" / "narration_timeline.json"
HF_DIR = PROJECT_DIR / "hyperframes"
COMP_DIR = HF_DIR / "compositions"

HIGHLIGHT_WORDS = {
    "CIUDAD", "RÍO", "SIETE", "PUENTES", "REPETIR", "KÖNIGSBERG", "LLUVIA",
    "ATRAPADOS", "ÚLTIMO", "LEONHARD", "EULER", "PANTUFLAS", "IMPOSIBLE",
    "CUATRO", "PUNTOS", "NORTE", "SUR", "CENTRO", "ESTE", "LÍNEAS", "GRAFOS",
    "ZAPATOS", "ZONA", "SECRETO", "CAMINOS", "PAR", "IMPARES", "LÁPIZ",
    "CUADRADO", "DIAGONALES", "TRAZO", "CASITA", "COMPLETO", "GPS", "VUELOS",
    "INTERNET", "ROMBO", "CRUZ", "TRIÁNGULO", "COMENTA", "A", "B",
}


def main() -> None:
    data = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    segs = {s["id"]: s for s in data["segments"]}
    total_dur = float(data["total_duration"])
    captions = data["captions"]

    s_hk = segs["hook"]
    s_sh = segs["super_hook"]
    s_ol = segs["open_loop"]
    s_b1 = segs["body_1"]
    s_ac = segs["actor_scene"]
    s_r1 = segs["re_hook_1"]
    s_b2 = segs["body_2"]
    s_r2 = segs["re_hook_2"]
    s_b3 = segs["body_3"]
    s_b4 = segs["body_4"]
    s_ct = segs["cta"]

    cuts = [
        # Hook: pixel-locked aerial 1736 Königsberg map showing the 4 zones & 7 bridges
        (0.0, "assets/clips/illus_01_map_lock.mp4", 0.0),
        # Super Hook: stays locked during live green walk path -> cuts to Veo rainy citizen -> blocked bridge
        (float(s_sh["start"]), "assets/clips/illus_01_map_lock.mp4", 0.0),
        (utt(s_sh, 2, 0.55) - 1.2, "assets/clips/flow_konigsberg_citizen_motion.mp4", 0.0),
        (utt(s_sh, 2, 0.55) + 0.6, "assets/clips/illus_02_blocked_wide.mp4", 0.0),
        # Open Loop: Euler in cozy robe & slippers sketching dots/lines with tea
        (float(s_ol["start"]), "assets/clips/illus_03_slippers_wide.mp4", 0.0),
        (utt(s_ol, 1, 0.45), "assets/clips/illus_03_slippers_close.mp4", 0.3),
        # Body 1: pixel-locked map transforms into 4 graph nodes (N,S,C,E) + 7 arcs
        (float(s_b1["start"]), "assets/clips/illus_01_map_lock.mp4", 0.0),
        # Actor Scene: young 29-year-old Euler speaking directly
        (float(s_ac["start"]), "assets/clips/scene_05_euler_young_speaking.mp4", 0.0),
        # Re-Hook 1: Euler's study rule
        (float(s_r1["start"]), "assets/clips/illus_03_slippers_close.mp4", 0.4),
        (utt(s_r1, 2, 0.60), "assets/clips/flow_euler_young_29_close.mp4", 0.3),
        # Body 2: glowing abstract graph ambiance for Entry + Exit = Even
        (float(s_b2["start"]), "assets/clips/scene_03_glowing_graph_bridges.mp4", 0.0),
        (utt(s_b2, 2, 0.60), "assets/clips/scene_03_close.mp4", 1.2),
        # Re-Hook 2 + Body 3: walnut desk & pencil for Square + 2 Diagonals vs La Casita
        (float(s_r2["start"]), "assets/clips/illus_04_one_stroke_wide.mp4", 0.0),
        (float(s_b3["start"]), "assets/clips/illus_04_desk_lock.mp4", 0.0),
        # Body 4: locked map for (3,3,3,5) verdict -> transitions to modern GPS/flight network globe
        (float(s_b4["start"]), "assets/clips/illus_01_map_lock.mp4", 0.0),
        (utt(s_b4, 3, 0.65), "assets/clips/illus_05_gps_zoom.mp4", 0.0),
        # CTA: dark drafting desk for A vs B challenge -> clean glowing globe behind brand outro
        (float(s_ct["start"]), "assets/clips/illus_04_desk_lock.mp4", 0.0),
        (max(float(s_ct["start"]) + 2.0, total_dur - 3.5), "assets/clips/illus_05_gps_zoom.mp4", 1.5),
    ]

    bg_slots = build_cuts_slots(cuts, total_dur)
    flash_times = [
        float(s_sh["start"]), float(s_ol["start"]), float(s_ac["start"]),
        float(s_b2["start"]), float(s_b3["start"]), float(s_b4["start"]), float(s_ct["start"]),
    ]

    COMP_DIR.mkdir(parents=True, exist_ok=True)
    hud_path = COMP_DIR / "hud.html"
    if hud_path.exists():
        hud_path.unlink()

    music_res = apply_music_director(PROJECT_DIR, forced_track_id="pizzicato_curiosity")
    (HF_DIR / "index.html").write_text(
        build_minidoc_index_html(
            total_dur,
            build_bg_timeline_tags(bg_slots),
            "assets/math/manim_full.webm",
            music_res["audio_tags"],
        ),
        encoding="utf-8",
    )
    (COMP_DIR / "captions.html").write_text(build_captions_html(captions, HIGHLIGHT_WORDS), encoding="utf-8")
    (COMP_DIR / "fx.html").write_text(build_fx_html(flash_times), encoding="utf-8")
    print(f"Built Mini-Doc siete-puentes-konigsberg HF: {total_dur:.2f}s, {len(bg_slots)} cuts, {len(captions)} captions.")
    print(f"Dynamic Music Plan: {music_res['plan']['selected_track']['id']} (BPM={music_res['plan']['selected_track']['bpm']}, points={music_res['plan']['automation_points']}, sfx={music_res['plan']['sfx_count']})")


if __name__ == "__main__":
    main()
