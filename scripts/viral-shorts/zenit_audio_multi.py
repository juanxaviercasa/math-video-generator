#!/usr/bin/env python3
"""Shared multi-voice Edge TTS narrator/actor generator & warm emotional BGM bed."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path

import numpy as np

SR = 48000
DEFAULT_VOICE = "es-MX-JorgeNeural"
VTT_TIME_RE = re.compile(
    r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})"
)


def resolve_edge_tts(project_dir: Path) -> str:
    repo_root = project_dir.parents[2]
    venv_edge = repo_root / ".venv" / "Scripts" / "edge-tts.exe"
    return str(venv_edge) if venv_edge.exists() else (shutil.which("edge-tts") or "edge-tts")


def parse_vtt_seconds(ts: str) -> float:
    ts = ts.replace(",", ".")
    hh, mm, ss = ts.split(":")
    return int(hh) * 3600 + int(mm) * 60 + float(ss)


def parse_vtt_cues(vtt_path: Path) -> list[dict]:
    cues: list[dict] = []
    lines = vtt_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        m = VTT_TIME_RE.search(lines[i])
        if m:
            st = parse_vtt_seconds(m.group(1))
            en = parse_vtt_seconds(m.group(2))
            i += 1
            txt_parts = []
            while i < len(lines) and lines[i].strip():
                txt_parts.append(lines[i].strip())
                i += 1
            txt = " ".join(txt_parts).strip()
            if txt:
                cues.append({"start": st, "end": en, "text": txt})
        i += 1
    return cues


def split_into_short_captions(
    text: str,
    start: float,
    end: float,
    *,
    max_words: int = 3,
    is_dialogue: bool = False,
    speaker: str | None = None,
) -> list[dict]:
    """Split a cue or phrase into 2-3 word kinetic TikTok captions proportionally."""
    words = text.split()
    if not words:
        return []
    chunks = [words[i : i + max_words] for i in range(0, len(words), max_words)]
    total_chars = sum(len(" ".join(c)) for c in chunks) or 1
    dur = max(0.25, end - start)
    out = []
    cursor = start
    for idx, chunk in enumerate(chunks):
        phrase = " ".join(chunk)
        frac = len(phrase) / total_chars
        cdur = dur * frac if idx < len(chunks) - 1 else max(0.18, end - cursor)
        item = {
            "text": phrase,
            "start": round(cursor, 3),
            "end": round(min(end, cursor + cdur), 3),
        }
        if is_dialogue:
            item["is_dialogue"] = True
        if speaker:
            item["speaker"] = speaker
        out.append(item)
        cursor += cdur
    return out


def split_sentences_for_pacing(text: str) -> list[tuple[str, float]]:
    """Split text into measured clauses with strategic absorption pauses (no rushing)."""
    # Normalize ellipses into an explicit pause token before punctuation splitting
    prepared = re.sub(r"\s*\.\.\.\s*", " <PAUSE_LONG> ", text.strip())
    prepared = re.sub(r"\s*—\s*", " <PAUSE_MED> ", prepared)
    raw = re.split(r"(<PAUSE_LONG>|<PAUSE_MED>)|(?<=[.!?])\s+|(?<=[:;])\s+", prepared)

    parts: list[tuple[str, float]] = []
    for chunk in raw:
        if not chunk:
            continue
        if chunk == "<PAUSE_LONG>":
            if parts:
                prev_txt, _ = parts[-1]
                if not prev_txt.endswith((".", "!", "?", ":", ";")):
                    prev_txt += "."
                parts[-1] = (prev_txt, 0.90)
            continue
        if chunk == "<PAUSE_MED>":
            if parts:
                prev_txt, _ = parts[-1]
                if not prev_txt.endswith((".", "!", "?", ":", ";")):
                    prev_txt += ","
                parts[-1] = (prev_txt, 0.56)
            continue
        c = chunk.strip()
        if not c:
            continue
        if c.endswith("?") or c.endswith("!"):
            pause = 0.78
        elif c.endswith(":"):
            pause = 0.58
        elif c.endswith(";"):
            pause = 0.55
        else:
            pause = 0.62
        parts.append((c, pause))
    return parts or [(text.strip(), 0.0)]


TTS_PRONUNCIATIONS = [
    (re.compile(r"\bLeonhard\s+Euler\b", re.I), "Léonard Óiler"),
    (re.compile(r"\bEuler\b", re.I), "Óiler"),
    (re.compile(r"\bJohann\s+Bernoulli\b", re.I), "Yohan Bernuli"),
    (re.compile(r"\bBernoulli\b", re.I), "Bernuli"),
    (re.compile(r"\bChristian\s+Goldbach\b", re.I), "Crístian Góldbaj"),
    (re.compile(r"\bGoldbach\b", re.I), "Góldbaj"),
    (re.compile(r"\bHarald\s+Helfgott\b", re.I), "Járald Jélfgot"),
    (re.compile(r"\bHelfgott\b", re.I), "Jélfgot"),
    (re.compile(r"\bPierre\s+de\s+Fermat\b", re.I), "Piér de Fermá"),
    (re.compile(r"\bFermat\b", re.I), "Fermá"),
    (re.compile(r"\bPoincar[eé]\b", re.I), "Puancaré"),
    (re.compile(r"\bRiemann\b", re.I), "Ríman"),
    (re.compile(r"\bNavier[-\s]+Stokes\b", re.I), "Navier Stóuks"),
    (re.compile(r"\bYang[-\s]+Mills\b", re.I), "Yang Mils"),
    (re.compile(r"\bBirch[-\s]+Swinnerton[-\s]+Dyer\b", re.I), "Birch Suínerton Dáyer"),
    (re.compile(r"\barXiv\b", re.I), "árcajv"),
    (re.compile(r"\bDisquisitiones\s+Arithmeticae\b", re.I), "Disquisiciónes Aritméticae"),
    (re.compile(r"\b[EÉ]variste\s+Galois\b", re.I), "Evaríst Galuá"),
    (re.compile(r"\bGalois\b", re.I), "Galuá"),
    (re.compile(r"\bJoseph\s+Liouville\b", re.I), "Yósef Li-u-víl"),
    (re.compile(r"\bLiouville\b", re.I), "Li-u-víl"),
    (re.compile(r"\bPolytechnique\b", re.I), "Politécnic"),
    (re.compile(r"\b[EÉ]tienne\s+Midy\b", re.I), "Etién Midí"),
    (re.compile(r"\bMidy\b", re.I), "Midí"),
    (re.compile(r"\bP\s+vs\.?\s+NP\b", re.I), "pe contra ene pe"),
    (re.compile(r"\bQR\b"), "ku érre"),
]


def to_tts_phonetic(text: str) -> str:
    out = text
    for pat, repl in TTS_PRONUNCIATIONS:
        out = pat.sub(repl, out)
    return out


def restore_caption_orthography(text: str) -> str:
    restorations = [
        (r"\bL[eé]onard\s+[OÓ]iler\b", "Leonhard Euler"),
        (r"\b[OÓ]iler\b", "Euler"),
        (r"\bL[eé]onard\b", "Leonhard"),
        (r"\bYohan\s+Bernuli\b", "Johann Bernoulli"),
        (r"\bBernuli\b", "Bernoulli"),
        (r"\bYohan\b", "Johann"),
        (r"\bCr[ií]stian\s+G[oó]ldbaj\b", "Christian Goldbach"),
        (r"\bG[oó]ldbaj\b", "Goldbach"),
        (r"\bCr[ií]stian\b", "Christian"),
        (r"\bJ[aá]rald\s+J[eé]lfgot\b", "Harald Helfgott"),
        (r"\bJ[eé]lfgot\b", "Helfgott"),
        (r"\bJ[aá]rald\b", "Harald"),
        (r"\bPi[eé]r\s+de\s+Ferm[aá]\b", "Pierre de Fermat"),
        (r"\bFerm[aá]\b", "Fermat"),
        (r"\bPi[eé]r\b", "Pierre"),
        (r"\bPuancar[eé]\b", "Poincaré"),
        (r"\bR[ií]man\b", "Riemann"),
        (r"\bNavier\s+St[oó]uks\b", "Navier-Stokes"),
        (r"\bSt[oó]uks\b", "Stokes"),
        (r"\bYang\s+Mils\b", "Yang-Mills"),
        (r"\bBirch\s+Su[ií]nerton\s+D[aá]yer\b", "Birch-Swinnerton-Dyer"),
        (r"\b[aá]rcajv\b", "arXiv"),
        (r"\bDisquisici[oó]nes\s+Aritm[eé]ticae\b", "Disquisitiones Arithmeticae"),
        (r"\bEvar[ií]st\s+Galu[aá]\b", "Évariste Galois"),
        (r"\bGalu[aá]\b", "Galois"),
        (r"\bEvar[ií]st\b", "Évariste"),
        (r"\bY[oó]sef\s+Li-u-v[ií]l\b", "Joseph Liouville"),
        (r"\bLi-u-v[ií]l\b", "Liouville"),
        (r"\bY[oó]sef\b", "Joseph"),
        (r"\bPolit[eé]cnic\b", "Polytechnique"),
        (r"\bEti[eé]n\s+Mid[ií]\b", "Étienne Midy"),
        (r"\bMid[ií]\b", "Midy"),
        (r"\bEti[eé]n\b", "Étienne"),
        (r"\bpe\s+contra\s+ene\s+pe\b", "P vs NP"),
        (r"\bku\s+[eé]rre\b", "QR"),
    ]
    out = text
    for pat, repl in restorations:
        out = re.sub(pat, repl, out, flags=re.I)
    return out


def synth_single_utterance(
    tts_text: str,
    *,
    prefix: Path,
    voice: str,
    rate: str,
    pitch: str,
    edge_tts: str,
) -> tuple[Path, Path]:
    txt_file = prefix.with_suffix(".txt")
    raw_mp3 = prefix.parent / f"{prefix.name}_raw.mp3"
    wav_file = prefix.with_suffix(".wav")
    vtt_file = prefix.with_suffix(".vtt")
    meta_file = prefix.with_suffix(".meta")

    phonetic_text = to_tts_phonetic(tts_text)
    sig = f"v4|{voice}|{rate}|{pitch}|{phonetic_text}"
    if raw_mp3.exists() and vtt_file.exists() and wav_file.exists() and meta_file.exists():
        if meta_file.read_text(encoding="utf-8") == sig and wav_file.stat().st_size > 2000:
            return wav_file, vtt_file

    txt_file.write_text(phonetic_text, encoding="utf-8")
    for attempt in range(1, 5):
        try:
            subprocess.run(
                [
                    edge_tts,
                    "--voice",
                    voice,
                    f"--rate={rate}",
                    f"--pitch={pitch}",
                    "--file",
                    str(txt_file),
                    "--write-media",
                    str(raw_mp3),
                    "--write-subtitles",
                    str(vtt_file),
                ],
                check=True,
                capture_output=True,
                timeout=45,
            )
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 4:
                raise
            time.sleep(1.5 * attempt)

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_mp3),
            "-af",
            "silenceremove=start_periods=1:start_duration=0:start_threshold=-52dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_duration=0:start_threshold=-50dB:start_silence=0.06,areverse",
            "-ar",
            str(SR),
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(wav_file),
        ],
        check=True,
        capture_output=True,
    )
    meta_file.write_text(sig, encoding="utf-8")
    time.sleep(0.16)
    return wav_file, vtt_file


def synth_block(
    blk: dict,
    *,
    seg_dir: Path,
    edge_tts: str,
    default_voice: str = DEFAULT_VOICE,
) -> tuple[np.ndarray, list[dict], list[dict]]:
    """Synthesize block sentence-by-sentence with editorial breath pauses and return (mono_wav, local_cues, local_utterances)."""
    seg_dir.mkdir(parents=True, exist_ok=True)
    voice = blk.get("voice") or default_voice
    rate = blk.get("rate", "+2%")
    pitch = blk.get("pitch", "+0Hz")
    tts_text = blk["text"].replace("«", "").replace("»", "").strip()
    sentences = split_sentences_for_pacing(tts_text)

    wav_pieces: list[np.ndarray] = []
    local_cues: list[dict] = []
    local_utterances: list[dict] = []
    cursor = 0.0
    for idx, (sent, breath_after) in enumerate(sentences):
        pref = seg_dir / f"{blk['id']}_p{idx:02d}"
        wav_file, vtt_file = synth_single_utterance(
            sent, prefix=pref, voice=voice, rate=rate, pitch=pitch, edge_tts=edge_tts
        )
        arr = load_wav_mono(wav_file, target_rms=0.15)
        dur = len(arr) / SR
        local_utterances.append({"start": cursor, "end": cursor + dur, "text": sent})
        cues = parse_vtt_cues(vtt_file)
        if cues:
            raw_end = max(c["end"] for c in cues)
            scale = dur / max(raw_end, 0.2)
            for c in cues:
                local_cues.append({
                    "start": cursor + c["start"] * scale,
                    "end": cursor + c["end"] * scale,
                    "text": restore_caption_orthography(c["text"]),
                })
        else:
            local_cues.append({"start": cursor, "end": cursor + dur, "text": sent})
        wav_pieces.append(arr)
        cursor += dur
        if idx < len(sentences) - 1 and breath_after > 0:
            wav_pieces.append(np.zeros(int(round(breath_after * SR)), dtype=np.float32))
            cursor += breath_after

    return np.concatenate(wav_pieces), local_cues, local_utterances


def load_wav_mono(path: Path, target_rms: float | None = 0.14) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if target_rms and len(arr) > 0:
        rms = float(np.sqrt(np.mean(arr * arr)))
        if rms > 1e-4:
            gain = min(2.4, max(0.45, target_rms / rms))
            arr = np.clip(arr * gain, -0.95, 0.95)
    return arr


def save_wav_stereo(path: Path, left: np.ndarray, right: np.ndarray) -> None:
    l16 = np.clip(left * 32767.0, -32768, 32767).astype(np.int16)
    r16 = np.clip(right * 32767.0, -32768, 32767).astype(np.int16)
    stereo = np.column_stack([l16, r16]).reshape(-1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())


def generate_emotional_bgm(total_sec: float, out_wav: Path, mood: str = "dramatic") -> None:
    """Create warm ambient chord progressions tailored for dramatic curiosity & breakthrough."""
    n_samples = int(round(total_sec * SR))
    if mood == "dramatic":
        # Am9 -> Fmaj7 -> Dm9 -> E7sus4 (cinematic intensity)
        chords = [
            [110.00, 164.81, 220.00, 261.63, 329.63],
            [87.31, 174.61, 220.00, 261.63, 329.63],
            [146.83, 220.00, 261.63, 349.23],
            [123.47, 164.81, 246.94, 329.63],
        ]
    elif mood == "triumph":
        # Cmaj9 -> G/B -> Am7 -> Fmaj7 (inspiring discovery)
        chords = [
            [130.81, 196.00, 246.94, 293.66],
            [123.47, 196.00, 246.94, 392.00],
            [110.00, 196.00, 261.63, 329.63],
            [87.31, 174.61, 220.00, 329.63],
        ]
    else:
        # Warm documentary Dm9 -> Bbmaj7 -> Fmaj7 -> Csus2
        chords = [
            [146.83, 220.00, 261.63, 329.63],
            [116.54, 174.61, 220.00, 293.66],
            [174.61, 220.00, 261.63, 329.63],
            [130.81, 196.00, 261.63, 293.66],
        ]

    bar_sec = 4.0
    left = np.zeros(n_samples, dtype=np.float32)
    right = np.zeros(n_samples, dtype=np.float32)
    bar_idx = 0
    cursor = 0.0
    while cursor < total_sec:
        freqs = chords[bar_idx % len(chords)]
        start_i = int(round(cursor * SR))
        end_i = min(n_samples, int(round((cursor + bar_sec) * SR)))
        if end_i <= start_i:
            break
        lt = np.linspace(0, (end_i - start_i) / SR, end_i - start_i, endpoint=False)
        env = np.sin(np.pi * np.minimum(1.0, lt / bar_sec)) ** 0.55
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for k, f in enumerate(freqs):
            detune = 0.30 * (1 if k % 2 == 0 else -1)
            tone_l = np.sin(2 * np.pi * (f - detune) * lt) + 0.16 * np.sin(2 * np.pi * 2 * (f - detune) * lt)
            tone_r = np.sin(2 * np.pi * (f + detune) * lt) + 0.16 * np.sin(2 * np.pi * 2 * (f + detune) * lt)
            weight = 0.24 if k == 0 else 0.16
            pad_l += weight * tone_l
            pad_r += weight * tone_r
        pulse = 0.085 * np.exp(-((lt % 1.0) * 4.5)) * np.sin(2 * np.pi * freqs[0] * 0.5 * lt)
        left[start_i:end_i] += (pad_l * env + pulse).astype(np.float32) * 0.24
        right[start_i:end_i] += (pad_r * env + pulse).astype(np.float32) * 0.24
        cursor += bar_sec
        bar_idx += 1

    fade_in = min(int(0.8 * SR), n_samples)
    fade_out = min(int(1.6 * SR), n_samples)
    if fade_in > 0:
        ramp = np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
        left[:fade_in] *= ramp
        right[:fade_in] *= ramp
    if fade_out > 0:
        ramp = np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
        left[-fade_out:] *= ramp
        right[-fade_out:] *= ramp
    save_wav_stereo(out_wav, left, right)


def build_project_audio(project_dir: Path, mood: str = "dramatic", tail_sec: float = 1.6) -> dict:
    storyboard_path = project_dir / "storyboard.json"
    audio_dir = project_dir / "audio"
    seg_dir = audio_dir / "segments"
    hf_audio_dir = project_dir / "hyperframes" / "assets" / "audio"
    edge_tts = resolve_edge_tts(project_dir)

    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    blocks = storyboard["script_9_parts"]
    default_voice = storyboard.get("default_voice", DEFAULT_VOICE)
    mood = storyboard.get("bgm_mood", mood)

    audio_dir.mkdir(parents=True, exist_ok=True)
    seg_dir.mkdir(parents=True, exist_ok=True)
    hf_audio_dir.mkdir(parents=True, exist_ok=True)

    timeline_segments: list[dict] = []
    captions: list[dict] = []
    audio_chunks: list[np.ndarray] = []

    lead_in = 0.35
    audio_chunks.append(np.zeros(int(round(lead_in * SR)), dtype=np.float32))
    cursor = lead_in

    for blk in blocks:
        speech_wav, local_cues, local_utts = synth_block(
            blk, seg_dir=seg_dir, edge_tts=edge_tts, default_voice=default_voice
        )
        speech_dur = len(speech_wav) / SR
        pause = float(blk.get("pause", 0.44))
        voice = blk.get("voice") or default_voice
        speaker = blk.get("speaker")
        is_dialogue = bool(blk.get("is_dialogue", bool(speaker)))

        seg_start = cursor
        speech_end = seg_start + speech_dur
        seg_end = speech_end + pause

        for c in local_cues:
            cs = seg_start + c["start"]
            ce = seg_start + c["end"]
            captions.extend(
                split_into_short_captions(
                    c["text"],
                    cs,
                    ce,
                    max_words=3,
                    is_dialogue=is_dialogue,
                    speaker=speaker,
                )
            )

        seg_entry: dict = {
            "id": blk["id"],
            "voice": voice,
            "is_dialogue": is_dialogue,
            "text": blk["text"],
            "start": round(seg_start, 3),
            "speech_end": round(speech_end, 3),
            "end": round(seg_end, 3),
            "duration": round(seg_end - seg_start, 3),
            "utterances": [
                {
                    "start": round(seg_start + u["start"], 3),
                    "end": round(seg_start + u["end"], 3),
                    "text": u["text"],
                }
                for u in local_utts
            ],
        }
        if speaker:
            seg_entry["speaker"] = speaker
        timeline_segments.append(seg_entry)

        audio_chunks.append(speech_wav)
        if pause > 0:
            audio_chunks.append(np.zeros(int(round(pause * SR)), dtype=np.float32))
        cursor = seg_end

    audio_chunks.append(np.zeros(int(round(tail_sec * SR)), dtype=np.float32))
    total_dur = cursor + tail_sec

    mono_master = np.concatenate(audio_chunks)
    narration_wav = audio_dir / "narration_master.wav"
    save_wav_stereo(narration_wav, mono_master, mono_master)

    narration_mp3 = audio_dir / "narration_master.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(narration_wav),
            "-af",
            "loudnorm=I=-15:TP=-1.5:LRA=7",
            "-b:a",
            "192k",
            str(narration_mp3),
        ],
        check=True,
        capture_output=True,
    )

    bgm_wav = audio_dir / "bgm_warm_minimal.wav"
    bgm_mp3 = audio_dir / "bgm_warm_minimal.mp3"
    generate_emotional_bgm(total_dur, bgm_wav, mood=mood)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(bgm_wav), "-b:a", "192k", str(bgm_mp3)],
        check=True,
        capture_output=True,
    )

    shutil.copy2(narration_mp3, hf_audio_dir / "narration_master.mp3")
    shutil.copy2(bgm_mp3, hf_audio_dir / "bgm_warm_minimal.mp3")

    out_timeline = {
        "default_voice": default_voice,
        "bgm_mood": mood,
        "total_duration": round(total_dur, 3),
        "segments": timeline_segments,
        "captions": captions,
    }
    timeline_path = audio_dir / "narration_timeline.json"
    timeline_path.write_text(
        json.dumps(out_timeline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"[{project_dir.name}] Multi-voice audio + BGM ({mood}) complete: {total_dur:.2f}s, "
        f"{len(timeline_segments)} segments, {len(captions)} captions."
    )
    return out_timeline


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        raise SystemExit("Usage: python zenit_audio_multi.py <project_dir>")
    build_project_audio(Path(sys.argv[1]).resolve())
