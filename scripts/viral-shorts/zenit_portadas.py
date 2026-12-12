"""Compose Zénit thumbnail artwork with exact typeset equations and plots."""

import argparse
import subprocess

from manim import (
    Axes, DashedLine, Dot, ImageMobject, Line, Rectangle, RoundedRectangle,
    Scene, Text, VGroup, tempconfig,
)

import zenit_pilots as shared


OUT = shared.ROOT / "output" / "zenit-problemas-resueltos" / "publicacion"
DESIGNS = {
    "01-parabola": ("RAÍCES DE", "UNA PARÁBOLA", r"(x-3)^2-4=0", "#FFD281"),
    "02-valor-absoluto": ("GRAFICA EL", "VALOR ABSOLUTO", r"y=\left|x^2-4\right|", "#DFBCFF"),
    "03-sodio-potasio": ("¿POTASIO", "O NEÓN?", r"\mathrm{K}\quad\text{o}\quad\mathrm{Ne}", "#8CF1CB"),
    "04-infinitas-mitades": ("SERIE INFINITA", "DE MITADES", r"\frac12+\frac14+\frac18+\cdots", "#FFD281"),
}


def headline(text, color, size):
    line = Text(text, font="Bahnschrift", font_size=size, weight="BOLD", color=color)
    if line.width > 7.52:
        line.scale_to_fit_width(7.52)
    return line


class Cover(Scene):
    def __init__(self, key, **kwargs):
        self.key = key
        super().__init__(**kwargs)

    def construct(self):
        key = self.key
        first, second, tex, accent = DESIGNS[key]
        artwork = "03-sodio-potasio-vial.png" if key == "03-sodio-potasio" else f"{key}.png"
        art = ImageMobject(str(OUT / "_arte" / artwork))
        if art.width / art.height > 9 / 16:
            art.scale_to_fit_height(16)
        else:
            art.scale_to_fit_width(9)
        self.add(art)
        chemistry = key == "03-sodio-potasio"
        self.add(Rectangle(width=9, height=16, fill_color="#080C16",
                           fill_opacity=0.29 if chemistry else 0.39, stroke_width=0))
        self.add(
            headline(first, shared.WHITE, 72).move_to([0, 3.67, 0]),
            headline(second, accent, 67).move_to([0, 2.58, 0]),
        )
        formula_y = -3.70 if chemistry else 1.06
        formula_size = 70 if chemistry else 65
        equation = shared.formula(tex, max_width=6.55, size=formula_size, color=shared.WHITE)
        if equation.height > 1.01:
            equation.scale_to_fit_height(1.01)
        equation.move_to([0, formula_y, 0])
        back = RoundedRectangle(
            width=max(4.2, equation.width + 0.75), height=1.40, corner_radius=0.21,
            fill_color="#10192A", fill_opacity=0.91, color=accent, stroke_width=2.0,
        ).move_to(equation)
        if chemistry:
            self.add(headline("¿Cuál se parece al sodio?", shared.WHITE, 34).move_to([0, 1.35, 0]))
        self.add(back, equation)
        if key in ("01-parabola", "02-valor-absoluto"):
            self.graph(key, accent)
        if key == "04-infinitas-mitades":
            self.tiles(accent)

    def graph(self, key, accent):
        absolute = key == "02-valor-absoluto"
        xr = [-3.06, 3.06, 1] if absolute else [-0.06, 6.06, 1]
        ax = Axes(x_range=xr, y_range=[-4.7, 5.8, 2], x_length=6.2, y_length=3.35,
                  tips=False, axis_config={"color": "#8398AC", "include_ticks": False,
                                           "stroke_width": 2})
        ax.move_to([0, -1.70, 0])
        axis_x = Line(ax.c2p(xr[0], 0), ax.c2p(xr[1], 0),
                      color="#C8D9EA", stroke_width=3)
        axis = 0 if absolute else 3
        fn = lambda x: (x-axis)**2 - 4
        if absolute:
            parts = VGroup(
                ax.plot(fn, x_range=[-3.06, -2], color=shared.CYAN, stroke_width=7),
                ax.plot(fn, x_range=[2, 3.06], color=shared.CYAN, stroke_width=7),
                ax.plot(lambda x: -fn(x), x_range=[-2, 2], color=accent, stroke_width=7),
                DashedLine(ax.c2p(0, -4), ax.c2p(0, 4), color=accent,
                           dash_length=0.10, stroke_width=2),
            )
            # Keep the original arc as a quiet reference below the mirror axis.
            curve = ax.plot(fn, x_range=[-2, 2], color=accent, stroke_width=3).set_opacity(0.45)
            parts.add(curve)
        else:
            parts = ax.plot(fn, x_range=[-0.06, 6.06], color=accent, stroke_width=8)
        hits = VGroup(*[Dot(ax.c2p(x, 0), radius=0.095, color=shared.WHITE)
                        for x in (axis-2, axis+2)])
        self.add(ax, axis_x, parts, hits)

    def tiles(self, accent):
        width, height = 6.3, 2.75
        center_y = -1.85
        left = -width/2
        for denominator, color in [(2, "#62E9DE"), (4, accent), (8, "#62E9DE"),
                                   (16, accent), (32, "#62E9DE")]:
            span = width/denominator
            tile = Rectangle(width=span, height=height, color="#132330", stroke_width=2,
                             fill_color=color, fill_opacity=0.92)
            tile.move_to([left+span/2, center_y, 0])
            self.add(tile)
            if denominator <= 8:
                mark = shared.formula(r"\frac{1}{" + str(denominator) + "}", size=35, color="#152132")
                mark.move_to(tile)
                self.add(mark)
            left += span
        self.add(Rectangle(width=width, height=height, color="#D6E6E6", stroke_width=3)
                 .move_to([0, center_y, 0]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", choices=DESIGNS)
    parser.add_argument("--with-cover-frame", action="store_true")
    args = parser.parse_args()
    topic = args.topic
    png_dir = OUT / "_arte" / "render"
    jpg_dir = OUT / "portadas"
    png_dir.mkdir(parents=True, exist_ok=True)
    jpg_dir.mkdir(parents=True, exist_ok=True)
    jpg = jpg_dir / f"{topic}.jpg"
    with tempconfig({
        "frame_width": 9, "frame_height": 16, "pixel_width": 1080, "pixel_height": 1920,
        "save_last_frame": True, "write_to_movie": False, "image_dir": str(png_dir),
        "media_dir": str(png_dir), "output_file": topic,
        "verbosity": "WARNING", "progress_bar": "none",
    }):
        scene = Cover(topic)
        scene.render()
        rendered = scene.renderer.file_writer.image_file_path
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(rendered),
        "-frames:v", "1", "-q:v", "2", str(jpg),
    ], check=True)
    if args.with_cover_frame:
        export_with_cover(topic, jpg)


def export_with_cover(topic, jpg):
    original = OUT.parent / f"{topic}.mp4"
    out = OUT / "mp4-con-portada"
    work = OUT / "_arte" / "render" / topic
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    video = next(stream for stream in shared.probe(original)["streams"]
                 if stream["codec_type"] == "video")

    def ffmpeg(*arguments):
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-y", *arguments],
                       check=True, cwd=work)

    ffmpeg("-i", str(original), "-map", "0:v:0", "-c:v", "copy", "lesson.mp4")
    ffmpeg("-loop", "1", "-framerate", video["avg_frame_rate"], "-i", str(jpg),
           "-t", "1", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-video_track_timescale", video["time_base"].split("/")[1],
           "cover.mp4")
    (work / "clips.ffconcat").write_text(
        f"ffconcat version 1.0\nfile lesson.mp4\nduration {video['duration']}\nfile cover.mp4\n",
        encoding="ascii",
    )
    pending = out / f"{topic}.pending.mp4"
    ffmpeg("-f", "concat", "-i", "clips.ffconcat", "-i", str(original),
           "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-movflags", "+faststart", str(pending))
    output = shared.probe(pending)
    result = next(s for s in output["streams"] if s["codec_type"] == "video")
    if int(result["nb_frames"]) - int(video["nb_frames"]) != 24:
        raise ValueError(f"Unexpected number of appended cover frames for {topic}")
    pending.replace(out / f"{topic}.mp4")


if __name__ == "__main__":
    main()
