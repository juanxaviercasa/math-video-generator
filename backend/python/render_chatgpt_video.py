"""Local renderer for drafts validated by the ChatGPT video CLI."""

import asyncio
import math
import subprocess
import sys
import wave
from datetime import timedelta
from pathlib import Path

import numpy as np
import srt
from manimpango import list_fonts
from manim import (
    DOWN, UP, Axes, Circle, FadeIn, FadeOut, Group, ImageMobject, MathTex, Polygon,
    Rotate, RoundedRectangle, Scene, Text, VGroup, VMobject, tempconfig,
)

from synthesize_words import synthesize


FPS, RATE = 24, 48000
X = -0.2
WHITE, GOLD, CYAN = "#F7F9FF", "#FFD17A", "#62E9DE"
BACKGROUND = "#101829"
VOICE = "es-PE-AlexNeural"
FONTS = set(list_fonts())
FONT = next((font for font in ("Segoe UI", "DejaVu Sans", "Arial") if font in FONTS), "")


def ffmpeg(*args, cwd=None):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", *args], cwd=cwd)


def audio_samples(path):
    raw = ffmpeg("-i", str(path), "-vn", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-")
    return np.frombuffer(raw, dtype="<f4")


def fit(item, width=6.3, height=1.0):
    if item.width > width:
        item.scale_to_fit_width(width)
    if item.height > height:
        item.scale_to_fit_height(height)
    return item


def title(text, size=30, color=WHITE):
    return fit(Text(text, font=FONT, font_size=size, weight="BOLD", color=color))


def equation(tex, size=50):
    return fit(MathTex(tex, font_size=size, color=GOLD), height=0.94)


def panel(y, height):
    return RoundedRectangle(width=7, height=height, corner_radius=0.22,
                            color="#395676", fill_color="#182942", fill_opacity=1,
                            stroke_width=2).move_to([X, y, 0])


def picture(path, width=6.85, height=4.55):
    return fit(ImageMobject(str(path)), width, height).move_to([X, 1.5, 0])


def plot(spec):
    x0, x1 = spec["xRange"]
    y0, y1 = spec["yRange"]
    ax = Axes(x_range=[x0, x1, (x1-x0)/6], y_range=[y0, y1, (y1-y0)/6],
              x_length=6.32, y_length=4.25, tips=False,
              axis_config={"include_ticks": False, "color": "#839CB4"})
    ax.move_to([X, 1.45, 0])
    xx = np.linspace(x0, x1, 501)
    yy = np.polynomial.polynomial.polyval(xx, spec["coefficients"])
    if spec.get("absolute"):
        yy = np.abs(yy)
    visible, = np.where((yy >= y0) & (yy <= y1))
    pieces = np.split(visible, np.where(np.diff(visible) > 1)[0]+1)
    for piece in pieces:
        if len(piece) > 1:
            curve = VMobject(color=CYAN, stroke_width=6)
            curve.set_points_as_corners([ax.c2p(xx[i], yy[i]) for i in piece])
            ax.add(curve)
    ax.add(title("x", 22).next_to(ax.c2p(x1, 0), DOWN, buff=.13),
           title("y", 22).next_to(ax.c2p(0, y1), DOWN, buff=.08))
    return ax


class Video(Scene):
    def __init__(self, draft, assets, timings):
        self.draft, self.assets, self.timings = draft, assets, timings
        self.starts = []
        super().__init__()

    def construct(self):
        intro = self.draft["scenes"][0]
        objective = intro.get("latex")
        header = equation(objective) if objective else title(intro["heading"], 40)
        self.add(panel(5.62, 1.44), header.move_to([X, 5.62, 0]))
        art = None
        for index, (scene, timing) in enumerate(zip(self.draft["scenes"], self.timings, strict=True)):
            start = self.time
            self.starts.append(start + 0.12)
            if art is not None:
                self.remove(art)
            heading = title(scene["heading"], 38 if not index else 32)
            art = Group(panel(-3.45, 3.4), heading.move_to([X, -2.40, 0]))
            if scene.get("latex") and (index or scene["latex"] != objective):
                art.add(equation(scene["latex"]).move_to([X, -3.35, 0]))
            if scene.get("graph"):
                art.add(plot(scene["graph"]))
            elif scene.get("image"):
                art.add(picture(self.assets / scene["image"]))
            elif not index and objective:
                art.add(title(self.draft["title"], 42, CYAN).move_to([X, 1.75, 0]))
            if index:
                self.play(FadeIn(art, shift=UP*.10), run_time=0.22)
            else:
                self.add(art)
            total = (timing + 0.30 + scene.get("holdSeconds", 0))
            self.wait(max(1/FPS, math.ceil((total - (self.time-start))*FPS)/FPS))
        self.play(*[FadeOut(obj) for obj in list(self.mobjects)], run_time=.26)
        ring = Circle(radius=1.03, color=CYAN).move_to([X, 1.6, 0])
        points = [[X+math.cos(i*math.tau/6), 1.6+math.sin(i*math.tau/6), 0] for i in range(6)]
        emblem = VGroup(Polygon(*points[::2], color=GOLD), Polygon(*points[1::2], color=CYAN))
        brand = "ZÉNIT CIENCIA" if self.draft["brand"] == "ciencia" else "ZÉNIT MATEMÁTICA"
        self.add(ring, emblem, title(brand, 40).move_to([X, -0.2, 0]))
        self.play(Rotate(emblem, math.tau, about_point=ring.get_center()), run_time=1.6)


class Cover(Scene):
    def __init__(self, draft, assets):
        self.draft, self.assets = draft, assets
        super().__init__()

    def construct(self):
        spec = self.draft["cover"]
        self.add(title(spec["title"], 59).move_to([X, 3.42, 0]))
        if spec.get("latex"):
            self.add(equation(spec["latex"], 65).move_to([X, 2.02, 0]))
        if spec.get("image"):
            self.add(picture(self.assets / spec["image"], height=5).move_to([X, -1.05, 0]))
        elif spec.get("graph"):
            self.add(plot(spec["graph"]).move_to([X, -1.15, 0]))


def captions(path, start):
    words = list(srt.parse(path.read_text(encoding="utf-8")))
    group = []
    for word in words:
        if group and (len(" ".join(w.content for w in [*group, word])) > 29 or
                      (word.start-group[-1].end).total_seconds() > 0.32):
            yield make_caption(group, start)
            group = []
        group.append(word)
    if group:
        yield make_caption(group, start)


def make_caption(group, offset):
    delta = timedelta(seconds=offset)
    return srt.Subtitle(0, group[0].start+delta, group[-1].end+delta,
                        " ".join(w.content for w in group))


def write_ass(path, cues):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Voice,Arial,32,&H007AE0FF,&H00121B28,-1,1,2,0,2,104,137,264,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""

    def stamp(value):
        sec, fraction = divmod(round(value.total_seconds() * 100), 100)
        mins, sec = divmod(sec, 60)
        hours, mins = divmod(mins, 60)
        return f"{hours}:{mins:02d}:{sec:02d}.{fraction:02d}"

    lines = []
    for cue in cues:
        text = cue.content.translate({ord("\\"): "／", ord("{"): "(", ord("}"): ")"})
        lines.append(f"Dialogue: 0,{stamp(cue.start)},{stamp(cue.end)},Voice,,0,0,0,,{text}")
    path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def publish(draft, assets, output):
    work = output / "_render"
    work.mkdir()
    tracks, timings, subs = [], [], []
    for index, scene in enumerate(draft["scenes"]):
        voice, words = work / f"{index}.mp3", work / f"{index}.srt"
        asyncio.run(synthesize(VOICE, "+0%", voice, words, scene["narration"]))
        signal = audio_samples(voice)
        points = list(srt.parse(words.read_text(encoding="utf-8")))
        if not points or len(signal) == 0 or np.max(np.abs(signal)) < 0.02:
            raise ValueError(f"Escena {index+1} sin voz o marcas de tiempo.")
        stop = min(len(signal), round((points[-1].end.total_seconds()+0.23)*RATE))
        signal = signal[:stop]
        peak = np.max(np.abs(signal))
        tracks.append(signal * min(3.0, 0.8/peak))
        timings.append(len(signal)/RATE)
        subs.append(words)

    settings = {"pixel_width": 1080, "pixel_height": 1920, "frame_rate": FPS,
                "frame_width": 9, "frame_height": 16, "background_color": BACKGROUND,
                "media_dir": str(work), "video_dir": str(work), "progress_bar": "none",
                "verbosity": "WARNING"}
    with tempconfig({**settings, "output_file": "silent"}):
        scene = Video(draft, assets, timings)
        scene.render()
    master = np.zeros(round(scene.time*RATE), dtype=np.float32)
    cues = []
    end = 0
    for position, track, words in zip(scene.starts, tracks, subs, strict=True):
        start = round(position*RATE)
        if start < end or start+len(track) > len(master):
            raise ValueError(f"Solapamiento o truncamiento de narración a {position:.2f}s.")
        end = start+len(track)
        master[start:end] = track
        cues.extend(captions(words, position))
    (work / "captions.srt").write_text(srt.compose(cues, reindex=True), encoding="utf-8")
    write_ass(work / "captions.ass", cues)
    with wave.open(str(work / "voice.wav"), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes((master*32767).astype("<i2").tobytes())
    pending = work / "export.mp4"
    ffmpeg("-y", "-i", "silent.mp4", "-i", "voice.wav", "-map", "0:v:0", "-map", "1:a:0",
           "-vf", "ass=captions.ass", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
           "-b:a", "192k", "-movflags", "+faststart", pending.name, cwd=work)
    decoded = audio_samples(pending)
    for cue in cues:
        a, b = round(cue.start.total_seconds()*RATE), round(cue.end.total_seconds()*RATE)
        expected = master[a:b]
        if (len(expected) == 0 or len(decoded[a:b]) != len(expected) or
            np.sqrt(np.mean(expected**2)) < .008 or
            np.linalg.norm(decoded[a:b]-expected) > .30*np.linalg.norm(expected)):
            raise ValueError(f"No se pudo verificar la voz a {a/RATE:.2f}s.")
    with tempconfig({**settings, "output_file": "cover", "save_last_frame": True, "write_to_movie": False}):
        cover = Cover(draft, assets)
        cover.render()
        picture_path = cover.renderer.file_writer.image_file_path
    ffmpeg("-y", "-i", str(picture_path), "-frames:v", "1", "-q:v", "2", str(output/"portada.jpg"))
    (output/"subtitulos.srt").write_bytes((work/"captions.srt").read_bytes())
    tik, yt = (draft["publication"][platform] for platform in ("tiktok", "youtube"))
    (output/"metadatos.txt").write_text(
        f"TIKTOK\n\n{tik['caption']}\n\n{' '.join(tik['hashtags'])}\n\n"
        f"YOUTUBE\n\n{yt['title']}\n\n{yt['description']}\n\nEtiquetas\n{', '.join(yt['tags'])}\n",
        encoding="utf-8",
    )
    pending.replace(output/"video.mp4")
    print(f"Audio verificado en {len(cues)} subtítulos.", flush=True)


if __name__ == "__main__":
    import json

    source, media, destination = map(Path, sys.argv[1:])
    publish(json.loads(source.read_text(encoding="utf-8")), media, destination)
