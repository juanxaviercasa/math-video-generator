#!/usr/bin/env python3
"""Automated CC0 music selector, retention-arc envelope builder, and HyperFrames audio mixer."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import urllib.request
import wave
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
BGM_BANK_DIR = REPO_ROOT / "assets" / "bgm_bank"
CATALOG_PATH = BGM_BANK_DIR / "catalog.json"
MEDIA_USE_SFX_DIR = Path(
    r"C:\Users\cabel\.gemini\config\skills\media-use\audio\assets\sfx"
)

# Default curated CC0 catalog downloaded from Openverse / Freesound (CC0 1.0 Public Domain)
DEFAULT_CATALOG = [
    {
        "id": "pizzicato_curiosity",
        "file": "cc0_pizzicato_curiosity.mp3",
        "source_url": "https://cdn.freesound.org/previews/636/636898_2346185-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 79.5,
        "bpm": 130.4,
        "skip_s": 0.0,
        "vocal_clash_mid": 0.09,
        "low_warmth": 0.88,
        "tags": ["konigsberg", "puentes", "grafo", "puzzle", "curiosity", "ciclicos", "didactic", "enigma", "dramatic"],
        "moods": ["curious", "dramatic", "energetic", "playful"],
    },
    {
        "id": "komiku_discovery",
        "file": "cc0_komiku_action_discovery.ogg",
        "source_url": "https://upload.wikimedia.org/wikipedia/commons/b/be/Komiku_-_12_-_Action_Discovery.ogg",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 99.0,
        "bpm": 96.8,
        "skip_s": 0.0,
        "vocal_clash_mid": 0.01,
        "low_warmth": 0.99,
        "tags": ["discovery", "olympiad", "action", "euclides", "primos", "gauss", "triumph"],
        "moods": ["triumph", "energetic", "upbeat"],
    },
    {
        "id": "epic_orchestra",
        "file": "cc0_epic_orchestra.mp3",
        "source_url": "https://cdn.freesound.org/previews/218/218744_2376154-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 217.2,
        "bpm": 85.7,
        "skip_s": 5.0,
        "vocal_clash_mid": 0.24,
        "low_warmth": 0.70,
        "tags": ["history", "epic", "geometry", "documentary", "biography", "triumph", "mystery"],
        "moods": ["dramatic", "triumph", "warm", "historical"],
    },
    {
        "id": "suspense_hurricane",
        "file": "cc0_suspense_orchestral_hurricane.mp3",
        "source_url": "https://cdn.freesound.org/previews/608/608813_3968818-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 116.5,
        "bpm": 130.4,
        "skip_s": 13.0,
        "vocal_clash_mid": 0.65,
        "low_warmth": 0.31,
        "tags": ["suspense", "urgency", "millennium", "duel", "crisis", "dramatic"],
        "moods": ["suspense", "dramatic", "thriller"],
    },
    {
        "id": "tension_crescendo",
        "file": "cc0_suspense_tension_crescendo.mp3",
        "source_url": "https://cdn.freesound.org/previews/360/360298_6584132-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 94.7,
        "bpm": 142.9,
        "skip_s": 0.0,
        "vocal_clash_mid": 0.71,
        "low_warmth": 0.11,
        "tags": ["olympiad", "speed", "puzzle", "challenge", "primes", "modulo"],
        "moods": ["energetic", "tension", "fast"],
    },
    {
        "id": "thriller_documentary",
        "file": "cc0_thriller_documentary_pack.mp3",
        "source_url": "https://cdn.freesound.org/previews/435/435370_7043405-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 119.3,
        "bpm": 110.0,
        "skip_s": 0.0,
        "vocal_clash_mid": 0.19,
        "low_warmth": 0.69,
        "tags": ["investigation", "conjecture", "enigma", "mysterious", "dark"],
        "moods": ["investigation", "mystery", "dark"],
    },
    {
        "id": "emotional_forgiveness",
        "file": "cc0_emotional_soundtrack_forgiveness.mp3",
        "source_url": "https://cdn.freesound.org/previews/478/478246_6900479-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 182.7,
        "bpm": 90.0,
        "skip_s": 4.0,
        "vocal_clash_mid": 0.50,
        "low_warmth": 0.43,
        "tags": ["emotional", "biography", "galois", "euler", "sacrifice", "inspiration"],
        "moods": ["emotional", "inspiring", "biography"],
    },
    {
        "id": "piano_documentary",
        "file": "cc0_piano_documentaries.mp3",
        "source_url": "https://cdn.freesound.org/previews/731/731621_15695547-hq.mp3",
        "license": "CC0 1.0 Public Domain",
        "duration_s": 88.7,
        "bpm": 96.0,
        "skip_s": 5.0,
        "vocal_clash_mid": 0.19,
        "low_warmth": 0.68,
        "tags": ["didactic", "functions", "trigonometry", "clean", "teaching", "piano"],
        "moods": ["didactic", "calm", "piano", "curious"],
    },
]

# Speech-ducking target gains by 9-part retention beat (calibrated to pair cleanly with carve.mjs --strength 0.40)
BEAT_VOICE_GAIN = {
    "hook": 0.48,
    "super_hook": 0.46,
    "open_loop": 0.44,
    "body_1": 0.38,
    "actor_scene": 0.36,
    "re_hook_1": 0.44,
    "body_2": 0.39,
    "re_hook_2": 0.46,
    "body_3": 0.48,
    "body_4": 0.48,
    "cta": 0.44,
}

BEAT_BREATH_GAIN = {
    "hook": 0.64,
    "super_hook": 0.58,
    "open_loop": 0.68,
    "body_1": 0.52,
    "actor_scene": 0.50,
    "re_hook_1": 0.60,
    "body_2": 0.54,
    "re_hook_2": 0.64,
    "body_3": 0.70,
    "body_4": 0.70,
    "cta": 0.58,
}


def ensure_catalog() -> list[dict]:
    BGM_BANK_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(
        json.dumps(DEFAULT_CATALOG, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def score_track_for_project(track: dict, storyboard: dict, total_dur: float) -> float:
    """Rank CC0 track by genre/mood fit, low vocal-band clash, and native duration fit."""
    slug = storyboard.get("slug", "").lower()
    title = storyboard.get("title", "").lower()
    mood = storyboard.get("bgm_mood", "dramatic").lower()
    text_blob = f"{slug} {title} {mood}"

    score = 0.0
    for tag in track.get("tags", []):
        if tag in text_blob:
            score += 2.5
    if mood in track.get("moods", []):
        score += 3.0

    # Reward tracks with naturally clean mid-range space (low clash with Spanish TTS)
    score += (1.0 - float(track.get("vocal_clash_mid", 0.5))) * 3.5
    # Prefer tracks long enough to play cleanly from skip_s with zero loop seams
    avail = float(track.get("duration_s", 60.0)) - float(track.get("skip_s", 0.0))
    if avail >= total_dur:
        score += 2.0
    else:
        score -= 1.0
    return round(score, 3)


def select_best_track(storyboard: dict, total_dur: float, forced_id: str | None = None) -> dict:
    catalog = ensure_catalog()
    if forced_id:
        for t in catalog:
            if t["id"] == forced_id:
                return t
        raise ValueError(f"Track id '{forced_id}' not found in {CATALOG_PATH}")
    ranked = sorted(
        catalog,
        key=lambda t: score_track_for_project(t, storyboard, total_dur),
        reverse=True,
    )
    return ranked[0]


def ensure_track_downloaded(track: dict) -> Path:
    src = BGM_BANK_DIR / track["file"]
    if src.exists() and src.stat().st_size > 10000:
        return src
    url = track.get("source_url")
    if not url:
        raise FileNotFoundError(f"Missing CC0 source track and no source_url: {src}")
    BGM_BANK_DIR.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "ZenitMathStudio/1.0"})
    src.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return src


def prepare_dynamic_bgm(track: dict, total_dur: float, out_mp3: Path) -> Path:
    """Trim quiet lead-in, crossfade-extend only if needed, highpass 45 Hz, and loudnorm to -16 LUFS."""
    src = ensure_track_downloaded(track)

    skip_s = float(track.get("skip_s", 0.0))
    avail = float(track["duration_s"]) - skip_s
    out_mp3.parent.mkdir(parents=True, exist_ok=True)

    if avail >= total_dur + 0.5:
        af = (
            f"highpass=f=45,"
            f"loudnorm=I=-16:TP=-1.5:LRA=7,"
            f"afade=t=in:st=0:d=0.18,"
            f"afade=t=out:st={max(0.5, total_dur - 1.5):.2f}:d=1.5"
        )
        cmd = [
            "ffmpeg", "-y", "-ss", f"{skip_s:.2f}", "-i", str(src),
            "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2",
            "-af", af, "-b:a", "192k", str(out_mp3),
        ]
    else:
        # Seamless 2.5s crossfade loop to reach exact total_dur (supports 1 or more extensions cleanly)
        tmp_wav = out_mp3.with_suffix(".tmp.wav")
        at_trim = max(10.0, avail)
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{skip_s:.2f}", "-i", str(src), "-t", f"{at_trim:.2f}", "-ar", "48000", "-ac", "2", str(tmp_wav)],
            check=True, capture_output=True,
        )
        xfade = 2.5
        fc = (
            f"[0:a]atrim=0:{at_trim:.2f}[a0];"
            f"[0:a]atrim=0:{at_trim:.2f}[a1];"
            f"[a0][a1]acrossfade=d={xfade:.1f}:c1=tri:c2=tri,"
            f"atrim=0:{total_dur:.3f},highpass=f=45,loudnorm=I=-16:TP=-1.5:LRA=7,"
            f"afade=t=in:st=0:d=0.18,afade=t=out:st={max(0.5, total_dur - 1.5):.2f}:d=1.5[out]"
        )
        cmd = [
            "ffmpeg", "-y", "-i", str(tmp_wav), "-filter_complex", fc,
            "-map", "[out]", "-ar", "48000", "-ac", "2", "-b:a", "192k", str(out_mp3),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        tmp_wav.unlink(missing_ok=True)
        return out_mp3

    subprocess.run(cmd, check=True, capture_output=True)
    return out_mp3


def build_retention_volume_automation(timeline: dict) -> dict:
    """Build HyperFrames volume envelope aligned to 9-part retention segments & breathing pauses (<=220 pts)."""
    total_dur = float(timeline["total_duration"])
    segs = timeline["segments"]
    points: list[dict] = [{"t": 0.0, "v": 0.68}]

    def add_pt(t: float, v: float) -> None:
        t_r = round(max(0.0, min(total_dur, t)), 3)
        v_r = round(max(0.0, min(1.0, v)), 3)
        if points and abs(points[-1]["t"] - t_r) < 0.04:
            points[-1] = {"t": t_r, "v": v_r}
        else:
            points.append({"t": t_r, "v": v_r})

    # Collect flat (start, end, bid, is_seg_end) utterance spans
    utt_spans: list[tuple[float, float, str, bool]] = []
    for seg in segs:
        bid = seg["id"]
        utts = seg.get("utterances") or [{"start": seg["start"], "end": seg["speech_end"]}]
        for idx, u in enumerate(utts):
            utt_spans.append((float(u["start"]), float(u["end"]), bid, idx == len(utts) - 1))

    # First word duck-in right before Hook voice enters
    first_st = utt_spans[0][0] if utt_spans else 0.35
    add_pt(max(0.05, first_st - 0.10), 0.68)
    add_pt(first_st + 0.04, BEAT_VOICE_GAIN.get(utt_spans[0][2], 0.42))

    for idx, (ust, uen, bid, is_seg_end) in enumerate(utt_spans):
        v_speech = BEAT_VOICE_GAIN.get(bid, 0.36)
        v_breath = BEAT_BREATH_GAIN.get(bid, 0.56)
        next_st = utt_spans[idx + 1][0] if idx + 1 < len(utt_spans) else total_dur
        next_bid = utt_spans[idx + 1][2] if idx + 1 < len(utt_spans) else "outro"
        gap = next_st - uen

        # Keep steady ducking during the spoken utterance
        add_pt(ust + 0.05, v_speech)
        add_pt(max(ust + 0.08, uen - 0.04), v_speech)

        # Breathe music UP cleanly during deliberate pauses >= 0.42s or segment transitions
        if gap >= 0.42:
            swell_v = v_breath if is_seg_end else min(v_breath, v_speech + 0.14)
            mid_t = uen + gap * 0.45
            add_pt(min(mid_t, uen + 0.22), swell_v)
            if idx + 1 < len(utt_spans):
                add_pt(max(uen + 0.25, next_st - 0.12), swell_v)
                add_pt(next_st + 0.04, BEAT_VOICE_GAIN.get(next_bid, 0.36))

    # Post-CTA tail lift & clean fadeout
    last_end = utt_spans[-1][1] if utt_spans else total_dur - 1.5
    if total_dur - last_end > 0.5:
        add_pt(min(total_dur - 0.8, last_end + 0.35), 0.58)
    add_pt(total_dur, 0.0)

    return {"version": 1, "lanes": [{"target": "volume", "points": points[:512]}]}


def install_studio_sfx(hf_sfx_dir: Path) -> dict[str, float]:
    """Copy crisp studio SFX from media-use and create a tight 2.0s riser; return exact ffprobe durations."""
    hf_sfx_dir.mkdir(parents=True, exist_ok=True)
    # Create tight 2.0s exponential riser tail from media-use 10s riser
    riser_src = MEDIA_USE_SFX_DIR / "riser.mp3"
    riser_2s = hf_sfx_dir / "riser_2s.mp3"
    if riser_src.exists():
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", "1.6", "-i", str(riser_src),
                "-t", "2.2", "-af", "afade=t=in:st=0:d=0.35,afade=t=out:st=1.95:d=0.25",
                "-ar", "48000", "-ac", "2", "-b:a", "192k", str(riser_2s),
            ],
            check=True, capture_output=True,
        )

    copies = ["impact-bass-1.mp3", "whoosh-short.mp3", "sparkle.mp3", "chime.mp3"]
    for name in copies:
        src = MEDIA_USE_SFX_DIR / name
        dst = hf_sfx_dir / name
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)

    durations: dict[str, float] = {}
    for p in hf_sfx_dir.glob("*.mp3"):
        dur = float(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                text=True,
            ).strip()
        )
        durations[p.name] = dur
    return durations


def apply_music_director(project_dir: Path, forced_track_id: str | None = None) -> dict:
    """Select best CC0 track, render normalized bgm_dynamic.mp3, install SFX, and return HyperFrames audio tags."""
    storyboard = json.loads((project_dir / "storyboard.json").read_text(encoding="utf-8"))
    timeline = json.loads((project_dir / "audio" / "narration_timeline.json").read_text(encoding="utf-8"))
    total_dur = float(timeline["total_duration"])

    hf_dir = project_dir / "hyperframes"
    hf_audio_dir = hf_dir / "assets" / "audio"
    hf_sfx_dir = hf_dir / "assets" / "sfx"

    track = select_best_track(storyboard, total_dur, forced_id=forced_track_id)
    bgm_out = hf_audio_dir / "bgm_dynamic.mp3"
    prepare_dynamic_bgm(track, total_dur, bgm_out)
    sfx_durations = install_studio_sfx(hf_sfx_dir)
    automation = build_retention_volume_automation(timeline)

    segs = {s["id"]: s for s in timeline["segments"]}
    s_sh, s_ol, s_b1, s_r1, s_b2, s_r2, s_b3, s_ct = (
        segs["super_hook"], segs["open_loop"], segs["body_1"],
        segs["re_hook_1"], segs["body_2"], segs["re_hook_2"], segs["body_3"], segs["cta"],
    )
    s_ac = segs.get("actor_scene")
    s_b4 = segs.get("body_4")

    sfx_cues = [
        {"file": "impact-bass-1.mp3", "start": 0.04, "volume": 0.28, "track": 5},
        {"file": "whoosh-short.mp3", "start": float(s_sh["start"]), "volume": 0.24, "track": 5},
        {"file": "riser_2s.mp3", "start": max(0.5, float(s_ol["start"]) - 1.9), "volume": 0.24, "track": 7},
        {"file": "whoosh-short.mp3", "start": float(s_b1["start"]), "volume": 0.24, "track": 5},
    ]
    if s_ac:
        sfx_cues.append({"file": "snap.mp3", "start": float(s_ac["start"]), "volume": 0.34, "track": 5})
    sfx_cues.extend([
        {"file": "warning.mp3", "start": float(s_r1["start"]), "volume": 0.24, "track": 5},
        {"file": "badge.mp3", "start": float(s_b2["start"]), "volume": 0.24, "track": 5},
        {"file": "riser_2s.mp3", "start": max(0.5, float(s_b3["start"]) - 1.9), "volume": 0.26, "track": 7},
        {"file": "impact-bass-1.mp3", "start": float((s_b4 or s_b3)["start"]), "volume": 0.30, "track": 5},
        {"file": "sparkle.mp3", "start": float(s_ct["start"]), "volume": 0.28, "track": 5},
    ])

    auto_attr = json.dumps(automation, separators=(",", ":")).replace('"', "&quot;")
    lines = [
        f'      <audio id="voice-main" class="clip" src="assets/audio/narration_master.mp3" data-start="0" data-duration="{total_dur:.2f}" data-volume="1.0" data-track-index="3"></audio>',
        f'      <audio id="bgm-main" class="clip" src="assets/audio/bgm_dynamic.mp3" data-start="0" data-duration="{total_dur:.2f}" data-automation="{auto_attr}" data-track-index="4"></audio>',
    ]
    for i, cue in enumerate(sfx_cues):
        fname = cue["file"]
        dur = sfx_durations.get(fname)
        if not dur:
            continue
        st = float(cue["start"])
        vol = float(cue.get("volume", 0.26))
        t_idx = int(cue.get("track", 5))
        if st + dur > total_dur - 0.05:
            continue
        lines.append(
            f'      <audio id="sfx-{i:02d}" class="clip" src="assets/sfx/{fname}" data-start="{st:.3f}" data-duration="{dur:.3f}" data-volume="{vol:.2f}" data-track-index="{t_idx}"></audio>'
        )

    plan = {
        "project": project_dir.name,
        "selected_track": track,
        "automation_points": len(automation["lanes"][0]["points"]),
        "sfx_count": len(lines) - 2,
        "bgm_path": str(bgm_out),
    }
    (hf_audio_dir / "music_plan.json").write_text(
        json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return {"audio_tags": "\n".join(lines), "plan": plan}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Apply dynamic CC0 BGM + retention ducking to a HyperFrames project")
    parser.add_argument("project_dir", type=Path)
    parser.add_argument("--track", type=str, default=None)
    args = parser.parse_args()
    res = apply_music_director(args.project_dir.resolve(), forced_track_id=args.track)
    print(json.dumps(res["plan"], indent=2, ensure_ascii=False))
