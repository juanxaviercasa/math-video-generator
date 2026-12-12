"""Render four Zénit shorts with Manim, Edge TTS and FFmpeg."""

import argparse
import asyncio
import json
import subprocess
import sys
import wave
from pathlib import Path

import edge_tts
import numpy as np
from PIL import Image, ImageOps
from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, Circle, Create, DashedLine, Dot, FadeIn, FadeOut,
    Flash, Group, Indicate,
    ImageMobject, Line, MathTex, Polygon, Rectangle, Rotate, RoundedRectangle,
    Scene, Text, VGroup, ValueTracker, always_redraw, config, linear,
    tempconfig,
)

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "output" / "zenit-cuatro"
OUTPUT = ROOT / "output" / "zenit-edicion-cinematica"
STILLS = OUTPUT / "_produccion" / "escenas"
sys.path.insert(0, str(Path(__file__).resolve().parent / "newton_girard"))
from build_audio_mix_newton_girard_v4 import sfx_chime, sfx_cross_thud, sfx_soft_pop

INK = "#091321"
PANEL = "#15283D"
WHITE = "#F5FAFF"
MUTED = "#B7CBE0"
CYAN = "#62E9DE"
GOLD = "#FFD17A"
X = -0.2

# Each beat carries narration and the two-line teaching card.
EPISODES = {
    "01-parabola": [
        ("¿Una parábola, dos respuestas?", "UNA PARÁBOLA", "¿DOS RESPUESTAS?"),
        ("Mira el eje horizontal. Cada cruce vale una solución.", "Un cruce, una solución", r"y=0"),
        ("Voy a bajar la curva dos veces. Adivina en cuál aparecen dos cruces.", "Dos movimientos", "¿Cuándo aparecen los dos cruces?"),
        ("Ahora está arriba. Cero contactos, cero soluciones reales.", "Ningún contacto", r"k>0"),
        ("¿Qué pasa si apenas toca la línea?", "¿Solo la toca?", "Sigue el vértice"),
        ("Toca una vez. La única solución es tres.", "Un contacto", r"x=3"),
        ("¿Y si bajo la curva cuatro unidades más? Mira los lados.", "Cuatro unidades más abajo", r"(x-3)^2=4"),
        ("Uno y cinco. Ambos están a dos pasos del tres.", "Dos soluciones reales", r"x=1\qquad x=5"),
        ("Prueba a moverla en el laboratorio de funciones.", "Mueve la parábola", "sistemazenit.com/empieza"),
    ],
    "02-valor-absoluto": [
        ("Tres pasos. ¿Uno o dos destinos?", "TRES PASOS", "¿UNO O DOS DESTINOS?"),
        ("En esta ecuación, la uve mide tu distancia al dos.", "Distancia al centro", r"x=2"),
        ("Marca los dos destinos en el dibujo sin despejar equis.", "El reto", "¿Dónde termina cada camino?"),
        ("Traza una línea a altura tres. Cuenta los cruces.", "Corta la curva", r"y=3"),
        ("Si puedes caminar a la derecha, ¿por qué no al revés?", "Gira en el centro", "Misma distancia"),
        ("Desde el dos, tres pasos a la derecha dan cinco.", "A la derecha", r"2+3=5"),
        ("Y ojo: a la izquierda, vas a cruzar el cero.", "A la izquierda", r"2-3"),
        ("Menos uno. Dos respuestas, a la misma distancia del centro.", "Dos soluciones", r"x=-1\qquad x=5"),
        ("Guarda este dibujo para el próximo ejercicio.", "Guarda el método", "Dos cruces, dos soluciones"),
    ],
    "03-sodio-potasio": [
        ("¿Qué tienen en común dos metales tan distintos?", "SODIO Y POTASIO", "¿POR QUÉ SE PARECEN?"),
        ("Sodio y potasio comparten la primera columna. Uno tiene once electrones. El otro, diecinueve.", "Grupo 1", "Misma columna, distinto número"),
        ("Mira el punto dorado. Al final veremos qué queda si los dos lo pierden.", "La clave está afuera", "Electrón de valencia"),
        ("Sodio: once electrones, con uno en la última capa.", "Sodio · 11 electrones", "2 · 8 · 1"),
        ("El potasio tiene una capa más. ¿Y afuera?", "Potasio", "Cuatro capas ocupadas"),
        ("También tiene un electrón en la última capa.", "Potasio · 19 electrones", "2 · 8 · 8 · 1"),
        ("Si ambos pierden un electrón, ¿queda la misma carga?", "Sale un electrón", r"-e^{-}"),
        ("Ambos forman iones de carga más uno. De ahí viene su parecido químico.", "Misma carga iónica", r"\mathrm{Na}^{+}\qquad\mathrm{K}^{+}"),
        ("Explora el grupo uno en la tabla de mi bio.", "Explora el grupo 1", "Tabla interactiva en la bio"),
    ],
    "04-infinitas-mitades": [
        ("¿Llenar esto dejando siempre un hueco?", "SIEMPRE QUEDA UN HUECO", "¿SE LLENA EL RECTÁNGULO?"),
        ("El rectángulo vale uno. Pinta la mitad. Queda la otra mitad vacía.", "Primera franja", r"\frac{1}{2}"),
        ("Mira el hueco. En tres cortes vas a ver por qué importa.", "Mira el hueco", "Divide el resto en dos"),
        ("La siguiente franja vale un cuarto.", "Segunda franja", r"\frac{1}{2}+\frac{1}{4}"),
        ("El hueco se encoge. ¿Se volverá cero en algún corte?", "Otra mitad del hueco", "Cada corte deja un resto"),
        ("Añades un octavo. El hueco también vale un octavo.", "Tercera franja", r"\frac{1}{2}+\frac{1}{4}+\frac{1}{8}"),
        ("Nunca desaparece en un paso. Pero mira cómo se encoge.", "Se reduce a la mitad", r"\text{Hueco}=\frac{1}{2^n}"),
        ("En el límite, el hueco vale cero. La suma infinita vale uno.", "Suma infinita", r"\frac12+\frac14+\frac18+\cdots=1"),
        ("Guarda este dibujo para tus ejercicios de series.", "Guarda el dibujo", "Series geométricas"),
    ],
}

TITLES = {
    "01-parabola": ("¿DOS RESPUESTAS?", r"y=(x-3)^2+k"),
    "02-valor-absoluto": ("¿DÓNDE ESTÁN LAS SOLUCIONES?", r"|x-2|=3"),
    "03-sodio-potasio": ("¿POR QUÉ SE PARECEN?", r"\mathrm{Na}\quad\mathrm{K}"),
    "04-infinitas-mitades": ("¿CÓMO SUMAN UNO?", r"\frac12+\frac14+\frac18+\cdots"),
}


def label(text, size=25, color=WHITE, width=6.35):
    item = Text(text, font="Segoe UI", font_size=size, weight="BOLD", color=color)
    if item.width > width:
        item.scale_to_fit_width(width)
    return item


def panel(y, height):
    return RoundedRectangle(
        width=7, height=height, corner_radius=0.22, color="#35536D",
        fill_color=PANEL, fill_opacity=1, stroke_width=2,
    ).move_to([X, y, 0])


def formula(tex, max_width=6.3, size=52, color=GOLD):
    item = MathTex(tex, font_size=size, color=color)
    if item.width > max_width:
        item.scale_to_fit_width(max_width)
    return item


class Pilot(Scene):
    def __init__(self, name, clips, **kwargs):
        self.name = name
        self.clips = clips
        self.cues = []
        self.hits = []
        super().__init__(**kwargs)

    def card(self, heading, detail):
        is_math = "\\" in detail or detail.startswith(("x=", "y=", "2+", "2-", "k>", "|x"))
        content = formula(detail) if is_math else label(detail, 27, MUTED)
        card = VGroup(
            panel(-3.45, 3.4),
            label(heading, 32, WHITE).move_to([X, -2.44, 0]),
            content.move_to([X, -3.24, 0]),
        )
        card.add(Line([X - 3.16, -3.87, 0], [X + 3.16, -3.87, 0],
                      color="#46617A", stroke_width=1.4))
        return card

    def photo_shot(self, heading, detail, *, macro=False):
        source = STILLS / f"{self.name}.png"
        with Image.open(source) as image:
            still = ImageOps.fit(image.convert("RGB"), (540, 960))
            pixels = np.asarray(still, dtype=float)
        # The lower scrim keeps burned-in captions legible over a moving shot.
        y = np.linspace(0, 1, 960)
        scrim = 1 - 0.63 * np.clip((y - 0.63) / 0.30, 0, 1)
        scrim -= 0.44 * np.clip((0.28 - y) / 0.28, 0, 1)
        photo = ImageMobject((pixels * scrim[:, None, None]).astype(np.uint8))
        photo.scale_to_fit_width(9.12 if not macro else 10.4)
        if macro:
            photo.shift(LEFT * 0.35)
        lines = VGroup(
            label(heading, 41, WHITE, 6.7),
            label(detail, 37, GOLD, 6.7),
        ).arrange(DOWN, buff=0.22).move_to([X, 5.83, 0])
        shot = Group(photo, lines).set_z_index(10)
        # Move the photo independently, leaving the title anchored.
        direction = LEFT if macro else RIGHT
        photo.add_updater(lambda item, dt: item.scale(1 + 0.033 * dt)
                          .shift(direction * 0.12 * dt))
        return shot

    def construct(self):
        title, equation = TITLES[self.name]
        yy, xx = np.mgrid[-1:1:640j, -1:1:360j]
        glow = np.exp(-2.8 * (xx - 0.4) ** 2 - 2 * (yy + 0.3) ** 2)
        base = np.array([7, 13, 24])
        tint = np.array({
            "01-parabola": [10, 25, 38],
            "02-valor-absoluto": [30, 10, 42],
            "03-sodio-potasio": [6, 37, 30],
            "04-infinitas-mitades": [41, 23, 8],
        }[self.name])
        gradient = (base + glow[:, :, None] * tint).astype(np.uint8)
        self.background = ImageMobject(gradient).scale_to_fit_width(9)
        self.add(self.background)
        header = VGroup(
            label(title, 24, CYAN).move_to([X, 6.8, 0]),
            panel(5.62, 1.44),
            formula(equation, size=53).move_to([X, 5.62, 0]),
        )
        self.add(header)
        visual_beat = {
            "01-parabola": self.parabola,
            "02-valor-absoluto": self.absolute,
            "03-sodio-potasio": self.chemistry,
            "04-infinitas-mitades": self.series,
        }[self.name]
        card = None
        intro = self.photo_shot(*EPISODES[self.name][0][1:])
        self.add(intro)
        for index, ((_, heading, detail), (audio, duration, words)) in enumerate(
            zip(EPISODES[self.name], self.clips, strict=True)
        ):
            start = self.time
            offset = 0.04 if index == 0 else 0.07
            self.add_sound(str(audio), time_offset=offset)
            self.cues.extend(caption_cues(words, start + offset))
            if index == 8:
                self.outro()
            else:
                next_card = self.card(heading, detail)
                if card is not None:
                    self.remove(card)
                card = next_card
                self.add(card)
                if index == 1:
                    self.play(FadeOut(intro, shift=LEFT * 0.36), run_time=0.32)
                if index == 3:
                    self.play(
                        FadeOut(header[0], shift=UP * 0.2),
                        header[1].animate.shift(DOWN * 0.44).stretch(0.86, 1),
                        header[2].animate.shift(DOWN * 0.44),
                        run_time=0.33,
                    )
                if index == 4:
                    cutaway = self.photo_shot(heading, detail, macro=True)
                    self.play(FadeIn(cutaway, shift=RIGHT * 0.22), run_time=0.24)
                    self.wait(0.64)
                    self.play(FadeOut(cutaway, shift=LEFT * 0.26), run_time=0.27)
                visual_beat(index)
                if index in (1, 3, 5, 7):
                    self.play(Indicate(card[2], color=GOLD, scale_factor=1.10), run_time=0.32)
            if index in (0, 1, 3, 4, 5, 7, 8):
                self.hits.append((index, start))
            self.wait(max(1 / config.frame_rate, duration + 0.09 - (self.time - start)))

    def axes(self, x_range, y_range):
        axes = Axes(
            x_range=x_range, y_range=y_range, x_length=6.15, y_length=4.3,
            tips=False, axis_config={"color": MUTED, "stroke_width": 2},
        ).move_to([X, 1.35, 0])
        return axes

    def parabola(self, index):
        if index == 0:
            self.graph = axes = self.axes([0, 6, 1], [-5, 6, 1])
            self.height = height = ValueTracker(2.5)
            curve = always_redraw(lambda: axes.plot(
                lambda x: (x - 3) ** 2 + height.get_value(),
                x_range=[max(0, 3 - np.sqrt(5.85 - height.get_value())),
                         min(6, 3 + np.sqrt(5.85 - height.get_value()))],
                color=CYAN, stroke_width=6,
            ))
            roots = always_redraw(lambda: VGroup(*[
                Dot(axes.c2p(3 + offset, 0), radius=0.11, color=GOLD)
                for offset in (
                    [] if height.get_value() > 0 else
                    [0] if height.get_value() == 0 else
                    [-np.sqrt(-height.get_value()), np.sqrt(-height.get_value())]
                )
            ]))
            self.add(axes, curve, roots)
            self.play(height.animate.set_value(1.6), run_time=1.35)
        if index == 1:
            self.play(Create(Line(
                self.graph.c2p(0, 0), self.graph.c2p(6, 0), color=GOLD, stroke_width=3,
            ).set_opacity(0.65)), run_time=0.55)
        if index == 2:
            self.axis_mark = formula("y=0", size=27).next_to(
                self.graph.c2p(5.95, 0), DOWN, buff=0.24).shift(LEFT * 0.35)
            self.play(FadeIn(self.axis_mark, shift=RIGHT * 0.18), run_time=0.35)
        if index == 4:
            self.play(self.height.animate.set_value(0.45), run_time=1.0)
        if index == 5:
            self.play(self.height.animate.set_value(0), run_time=0.65)
            self.add(label("3", 22, GOLD).next_to(self.graph.c2p(3, 0), DOWN, buff=0.17))
            self.play(Flash(self.graph.c2p(3, 0), color=GOLD, flash_radius=0.29), run_time=0.35)
        if index == 6:
            self.play(self.height.animate.set_value(-4), run_time=1.55)
        if index == 7:
            marks = VGroup(*[
                label(str(x), 22, GOLD).next_to(self.graph.c2p(x, 0), direction, buff=0.16)
                for x, direction in [(1, UP), (5, UP)]
            ])
            self.play(FadeIn(marks, shift=UP * 0.12),
                      *[Flash(self.graph.c2p(x, 0), color=GOLD, flash_radius=0.25)
                        for x in (1, 5)], run_time=0.45)

    def absolute(self, index):
        if index == 0:
            self.graph = axes = self.axes([-2, 6, 1], [-1, 5, 1])
            self.add(axes)
            v = axes.plot(lambda x: abs(x - 2), x_range=[-2, 6], color=CYAN, stroke_width=6)
            self.play(Create(v), run_time=0.85)
        if index == 1:
            base = self.graph.c2p(2, 0)
            self.add(Dot(base, radius=0.085, color=CYAN), label("2", 22).next_to(base, DOWN))
        if index == 2:
            self.symmetry = DashedLine(
                self.graph.c2p(2, 0), self.graph.c2p(2, 4.5),
                color="#A890F9", stroke_width=3,
            )
            self.play(Create(self.symmetry), run_time=0.52)
        if index == 3:
            self.play(Create(Line(
                self.graph.c2p(-2, 3), self.graph.c2p(6, 3), color=GOLD, stroke_width=4,
            )), run_time=0.68)
        if index in (5, 7):
            x = 5 if index == 5 else -1
            meet = self.graph.c2p(x, 3)
            projection = Line(meet, self.graph.c2p(x, 0), color=CYAN, stroke_opacity=0.55)
            mark = VGroup(Dot(meet, radius=0.11, color=GOLD),
                          label(str(x), 24, GOLD).next_to(meet, UP, buff=0.14))
            ruler = Line(self.graph.c2p(2, 0), self.graph.c2p(x, 0),
                         color=GOLD, stroke_width=5)
            self.play(Create(ruler), run_time=0.38)
            self.play(Create(projection), FadeIn(mark, shift=UP * 0.2),
                      Flash(meet, color=GOLD, flash_radius=0.27), run_time=0.55)

    def shell(self, distribution, symbol, x):
        center = np.array([x, 1.35, 0])
        group = VGroup()
        for shell, electrons in enumerate(distribution):
            outer = shell == len(distribution) - 1
            radius = 0.39 + shell * 0.28
            color = GOLD if outer else "#57758D"
            group.add(Circle(radius=radius, color=color, stroke_width=2).move_to(center))
            for angle in np.linspace(np.pi / 2, 5 * np.pi / 2, electrons, endpoint=False):
                offset = radius * np.array([np.cos(angle), np.sin(angle), 0])
                group.add(Dot(center + offset, radius=0.075 if outer else 0.045, color=color))
        group.add(label(symbol, 25, CYAN).move_to(center))
        return group

    def chemistry(self, index):
        if index == 0:
            photo = ASSETS / "laboratorio.png"
            if photo.exists():
                with Image.open(photo) as image:
                    crop = ImageOps.fit(image.convert("RGB"), (528, 360))
                    self.chem_visual = ImageMobject(np.asarray(crop)).scale_to_fit_width(6.6)
                self.chem_visual.move_to([X, 1.55, 0])
            else:
                self.chem_visual = VGroup(*[
                    self.shell(distribution, symbol, x)
                    for distribution, symbol, x in [([2, 8, 1], "Na", -1.8), ([2, 8, 8, 1], "K", 1.4)]
                ])
            self.add(self.chem_visual)
            self.play(self.chem_visual.animate.scale(1.05), run_time=1.15)
        if index == 1:
            cells = VGroup(*[
                VGroup(
                    RoundedRectangle(width=1.65, height=0.9, corner_radius=0.12,
                                     color=GOLD if symbol in ("Na", "K") else MUTED,
                                     fill_color=PANEL, fill_opacity=1),
                    label(symbol, 27, WHITE),
                )
                for symbol in ("H", "Li", "Na", "K")
            ]).arrange(DOWN, buff=0.14).move_to([X, 1.55, 0])
            self.play(FadeOut(self.chem_visual), FadeIn(cells), run_time=0.5)
            self.play(Indicate(cells[2], color=GOLD), Indicate(cells[3], color=GOLD), run_time=0.5)
            self.chem_visual = cells
        if index == 2:
            self.sodium = self.shell([2, 8, 1], "Na", -1.8)
            self.play(FadeOut(self.chem_visual), FadeIn(self.sodium), run_time=0.64)
        if index == 4:
            self.potassium = self.shell([2, 8, 8, 1], "K", 1.4)
            self.play(FadeIn(self.potassium), run_time=0.65)
        if index == 6:
            outgoing = [atom[-2].copy() for atom in (self.sodium, self.potassium)]
            self.add(*outgoing)
            self.play(
                FadeOut(self.sodium), FadeOut(self.potassium),
                FadeIn(self.shell([2, 8], "Na", -1.8)),
                FadeIn(self.shell([2, 8, 8], "K", 1.4)),
                outgoing[0].animate.shift(UP * 0.72 + LEFT * 0.4),
                outgoing[1].animate.shift(UP * 0.72 + RIGHT * 0.4),
                run_time=0.75,
            )
            self.play(FadeOut(outgoing[0]), FadeOut(outgoing[1]), run_time=0.24)
        if index == 7:
            ions = VGroup(formula(r"\mathrm{Na}^{+}"), formula(r"\mathrm{K}^{+}"))
            for ion, x in zip(ions, [-1.8, 1.4], strict=True):
                ion.move_to([x, -0.35, 0])
            self.play(FadeIn(ions, shift=UP * 0.16), run_time=0.55)

    def fill_fraction(self, power):
        width = 6.25 / 2 ** power
        left = X + 6.25 / 2 - 2 * width
        color = CYAN if power % 2 else GOLD
        portion = Rectangle(
            width=width, height=3.4, fill_color=color, fill_opacity=0.83, stroke_width=0,
        ).move_to([left + width / 2, 1.55, 0])
        if power <= 3:
            mark = formula(r"\frac{1}{" + str(2 ** power) + "}", size=30, color=INK)
            mark.move_to(portion)
            return VGroup(portion, mark)
        return portion

    def series(self, index):
        if index == 0:
            outline = Rectangle(width=6.25, height=3.4, color=MUTED, stroke_width=4)
            outline.move_to([X, 1.55, 0])
            self.play(Create(outline), run_time=0.55)
        if index in (1, 3, 5):
            self.play(FadeIn(self.fill_fraction((index + 1) // 2), shift=RIGHT * 0.07), run_time=0.52)
        if index == 2:
            remaining = Rectangle(width=3.125, height=3.4, color=GOLD, stroke_width=4)
            remaining.move_to([X + 1.5625, 1.55, 0])
            self.play(Create(remaining), run_time=0.38)
            self.play(FadeOut(remaining), run_time=0.30)
        if index == 6:
            for power in range(4, 9):
                self.play(FadeIn(self.fill_fraction(power)), run_time=0.22)

    def outro(self):
        self.play(*[FadeOut(obj) for obj in list(self.mobjects)
                    if obj is not self.background], run_time=0.28)
        center = np.array([X, 2.05, 0])
        rim = Circle(radius=1.13, color=CYAN, stroke_width=2).move_to(center)
        angles = np.pi / 2 + np.arange(6) * np.pi / 3
        points = [center + np.array([np.cos(a), np.sin(a), 0]) for a in angles]
        emblem = VGroup(
            Polygon(*points, color=CYAN, stroke_width=3),
            Polygon(*points[::2], color=GOLD, stroke_width=3),
            Polygon(*points[1::2], color=CYAN, stroke_width=3),
        )
        science = self.name == "03-sodio-potasio"
        wordmark = label("ZÉNIT CIENCIA" if science else "ZÉNIT MATEMÁTICA", 32)
        wordmark.move_to([X, 0.28, 0])
        cta = self.card(*EPISODES[self.name][-1][1:])
        self.add(rim, emblem, wordmark, cta)
        self.play(Rotate(emblem, angle=2 * np.pi, about_point=center), run_time=2.2, rate_func=linear)


def probe(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path),
    ], text=True)
    return json.loads(result)


async def narration(name, work, rate="+15%"):
    clips = []
    for index, (spoken, _, _) in enumerate(EPISODES[name]):
        path = work / f"{index:02d}.mp3"
        timing = path.with_suffix(".json")
        if not path.exists() or not timing.exists():
            temporary = path.with_suffix(".pending.mp3")
            engine = edge_tts.Communicate(
                spoken, voice="es-PE-AlexNeural", rate=rate, boundary="WordBoundary",
            )
            words = []
            with temporary.open("wb") as audio:
                async for part in engine.stream():
                    if part["type"] == "audio":
                        audio.write(part["data"])
                    elif part["type"] == "WordBoundary":
                        words.append([part["offset"] / 1e7, part["duration"] / 1e7, part["text"]])
            if not words:
                raise RuntimeError(f"Missing subtitle timing for {name}/{index}")
            tokens = spoken.split()
            if len(tokens) == len(words):
                for word, token in zip(words, tokens, strict=True):
                    word[2] = token
            # Trim the neural voice's trailing padding while leaving the final consonant.
            end = words[-1][0] + words[-1][1] + 0.25
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-i", str(temporary),
                "-t", f"{end:.3f}", "-codec:a", "libmp3lame", "-q:a", "2", str(path),
            ], check=True)
            temporary.unlink()
            timing.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
        clips.append((path, float(probe(path)["format"]["duration"]),
                      json.loads(timing.read_text(encoding="utf-8"))))
    return clips


def caption_cues(words, offset):
    groups = []
    group = []
    for word in words:
        if group and (len(" ".join([w[2] for w in group] + [word[2]])) > 27
                      or word[0] - group[-1][0] > 0.65):
            groups.append(group)
            group = []
        group.append(word)
    if group:
        groups.append(group)
    for index, group in enumerate(groups):
        start = group[0][0]
        end = group[-1][0] + group[-1][1] + 0.11
        if index + 1 < len(groups):
            end = min(end, groups[index + 1][0][0])
        yield start + offset, end + offset, " ".join(word[2] for word in group)


def write_captions(cues, work, name):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Narracion,Segoe UI,38,&H007AE0FF,&H00FFFFFF,&H00121B28,&H00121B28,-1,0,0,0,100,100,0,0,1,3,0,5,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""

    def timestamp(seconds, unit):
        ticks = round(seconds * unit)
        whole, fraction = divmod(ticks, unit)
        hours, remainder = divmod(whole, 3600)
        minutes, seconds = divmod(remainder, 60)
        if unit == 100:
            return f"{hours}:{minutes:02d}:{seconds:02d}.{fraction:02d}"
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{fraction:03d}"

    ass = []
    srt = []
    for index, (start, end, text) in enumerate(cues, 1):
        ass.append("Dialogue: 0,"
                   f"{timestamp(start, 100)},{timestamp(end, 100)},Narracion,,0,0,0,,"
                   r"{\pos(344,1001)\fad(30,45)}" + text)
        srt.append(f"{index}\n{timestamp(start, 1000)} --> {timestamp(end, 1000)}\n{text}")
    (work / "captions.ass").write_text(header + "\n".join(ass) + "\n", encoding="utf-8")
    (work / f"{name}.srt").write_text("\n\n".join(srt) + "\n", encoding="utf-8")


def write_score(scene, work):
    rate = 48000
    length = int(scene.time * rate)
    score = np.zeros(length, dtype=np.float32)
    pulse = np.arange(int(rate * 0.54)) / rate
    for beat, second in enumerate(np.arange(0, scene.time, 0.54)):
        start = round(second * rate)
        stop = min(length, start + len(pulse))
        t = pulse[:stop - start]
        frequency = [110, 164.81, 130.81, 146.83][beat // 4 % 4]
        envelope = np.minimum(1, 90 * t) * np.exp(-5 * t)
        score[start:stop] += 0.034 * envelope * (
            np.sin(2 * np.pi * frequency * t) + 0.24 * np.sin(4 * np.pi * frequency * t)
        )
    for index, second in scene.hits:
        start = round(second * rate)
        if index in (7, 8):
            effect = sfx_chime((440, 659.25, 880)) * 0.43
        elif index == 0:
            effect = sfx_cross_thud() * 0.48
        else:
            effect = sfx_soft_pop(500 + 55 * index) * 0.42
        stop = min(length, start + len(effect))
        score[start:stop] += effect[:stop - start]
    score[-rate // 2:] *= np.linspace(1, 0, rate // 2)
    with wave.open(str(work / "score.wav"), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        audio.writeframes((score.clip(-1, 1) * 32767).astype("<i2").tobytes())


def render(name, scene_class=Pilot, rate="+15%"):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    work = OUTPUT / "_produccion" / name
    work.mkdir(parents=True, exist_ok=True)
    clips = asyncio.run(narration(name, work, rate=rate))
    with tempconfig({
        "pixel_width": 1080, "pixel_height": 1920, "frame_rate": 30,
        "frame_width": 9, "frame_height": 16, "background_color": INK,
        "media_dir": str(work), "video_dir": str(work), "output_file": name,
        "progress_bar": "none", "verbosity": "WARNING",
    }):
        scene = scene_class(name, clips)
        scene.render()
    write_captions(scene.cues, work, name)
    write_score(scene, work)
    source = work / f"{name}.mp4"
    target = OUTPUT / f"{name}.mp4"
    pending = target.with_suffix(".pending.mp4")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
        "-i", "score.wav", "-filter_complex",
        "[0:v]ass=captions.ass[v];[0:a]loudnorm=I=-17:TP=-2:LRA=8,aresample=48000[voice];"
        "[voice][1:a]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.84:level=0:latency=1[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18",
        "-threads", "3", "-preset", "fast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-movflags", "+faststart", str(pending),
    ], check=True, cwd=work)
    info = probe(pending)
    streams = {stream["codec_type"]: stream for stream in info["streams"]}
    assert (streams["video"]["width"], streams["video"]["height"]) == (1080, 1920)
    assert streams["video"]["codec_name"] == "h264" and streams["audio"]["codec_name"] == "aac"
    pending.replace(target)
    (OUTPUT / f"{name}.srt").write_bytes((work / f"{name}.srt").read_bytes())
    print(f"{name}: {float(info['format']['duration']):.1f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", choices=EPISODES)
    parser.add_argument("--narration-only", action="store_true")
    args = parser.parse_args()
    if args.narration_only:
        audio_dir = OUTPUT / "_produccion" / args.episode
        audio_dir.mkdir(parents=True, exist_ok=True)
        asyncio.run(narration(args.episode, audio_dir))
    else:
        render(args.episode)
