"""Four Zénit lessons whose opening frame shows the problem being solved."""

import argparse
import asyncio
import json
import re
import shutil

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Axes, Create, DashedLine, Dot, FadeIn, FadeOut,
    Indicate, Line, MathTex, Rectangle, VGroup, ValueTracker, always_redraw, config,
)

import zenit_clases as lessons
import zenit_pilots as shared


OUTPUT = shared.ROOT / "output" / "zenit-problemas-resueltos"
ABSOLUTE = "02-valor-absoluto"
X, GOLD, CYAN, WHITE = shared.X, shared.GOLD, shared.CYAN, shared.WHITE
VIOLET = "#DBAFFD"
INK = "#131427"

OPENINGS = {
    "01-parabola": (
        "¿Cuántas raíces reales?",
        r"(x-3)^2-4=0",
        "Sin desarrollar el cuadrado",
        "¿Cuántas raíces reales tiene esta ecuación? Intenta verlo sin desarrollar el cuadrado.",
        "Una raíz es un valor de equis que da altura cero. Para ver qué hace el menos cuatro del enunciado, empecemos con más dos. Luego bajamos la curva hasta volver al ejercicio.",
    ),
    "03-sodio-potasio": (
        "¿Qué átomo se parece al sodio?",
        r"\text{A: }\mathrm{K}\qquad\text{B: }\mathrm{Ne}",
        "Potasio o neón",
        "¿Qué átomo se parece más al sodio en sus reacciones, el potasio o el neón?",
        "Para comparar cómo reaccionan los átomos, mira la última capa de electrones. Vamos a contar la del sodio y la del potasio.",
    ),
    "04-infinitas-mitades": (
        "¿Cuánto suma esta serie?",
        r"\frac12+\frac14+\frac18+\cdots",
        "Resuélvela con un dibujo",
        "¿Cuánto da un medio más un cuarto más un octavo y así para siempre?",
        "Toma un rectángulo de área uno. Cada fracción de la serie va a ocupar una parte. El espacio que queda vacío te dice cuánto falta para llegar a uno.",
    ),
}

ABS_BEATS = [
    ("goal", "¿Cómo graficarías esta función sin hacer una tabla larga?", "", ""),
    ("bars", "Primero mira estas dos barras doradas. Son de valor absoluto y encierran equis al cuadrado menos cuatro.", "Barras de valor absoluto", ""),
    ("inside", "Para empezar, dibuja lo que está entre las barras. Equis al cuadrado menos cuatro es la parábola normal, desplazada cuatro unidades hacia abajo.", "1 · Dibuja la función interior", r"$g(x)=x^2-4"),
    ("negative", "Vamos punto por punto. Cuando equis es cero, cero al cuadrado menos cuatro da menos cuatro. Ese punto está cuatro unidades debajo del eje equis.", "Prueba con x igual a cero", r"$g(0)=0^2-4=-4"),
    ("reflect_point", "Aquí entran las barras. El valor absoluto de menos cuatro es cuatro. Sube el punto cuatro unidades por encima del eje. La equis sigue siendo cero.", "Cambia la altura y conserva x", r"$|g(0)|=|-4|=4"),
    ("positive", "Ahora prueba equis igual a tres. Nueve menos cuatro da cinco. Como cinco ya es positivo, las barras lo dejan igual. Ese punto se queda arriba.", "Las alturas positivas se conservan", r"$g(3)=5\qquad |g(3)|=5"),
    ("zeros", "¿Dónde cambia el signo? Busca los puntos donde la altura es cero. Equis al cuadrado vale cuatro en menos dos y en dos. El valor absoluto de cero sigue siendo cero.", "2 · Marca los ceros", r"$g(x)=0\quad\Rightarrow\quad x=-2,\;2"),
    ("region", "Fíjate en el dibujo. Entre menos dos y dos, el arco violeta queda debajo del eje. Las ramas turquesa de fuera quedan arriba.", "Ubica el tramo negativo", r"$-2<x<2\quad\Rightarrow\quad g(x)<0"),
    ("flip", "Refleja solo el arco violeta. Los puntos de altura menos uno pasan a más uno. Los de menos cuatro pasan a más cuatro. Las ramas de fuera se quedan.", "3 · Refleja el arco bajo el eje", ""),
    ("done", "Listo. Esta es la gráfica del ejercicio. Los ceros quedaron en menos dos y dos. El centro quedó en altura cuatro. Por eso ves una doble uve.", "Gráfica final", ""),
    ("check", "Prueba el dibujo como en un simulacro. Si te preguntan dónde el valor absoluto vale tres, traza una línea a altura tres. ¿Cuántos cruces cuentas?", "Reto · Cuenta los cruces", r"$|x^2-4|=3"),
    ("answer", "Cuatro. Dos en el arco reflejado y otros dos en las ramas de fuera. Ya sabes cuántas soluciones buscar antes de hacer las cuentas.", "Cuatro intersecciones", ""),
    ("summary", "El método sirve con cualquier función dentro de las barras: dibuja la interior, ubica sus ceros y refleja cada tramo que quede debajo del eje equis.", "Dibuja · Marca · Refleja", ""),
    ("outro", "Guarda este método para tu próximo simulacro.", "Guarda el método", "para tu próximo simulacro"),
]


def replace_opening(name, original):
    heading, _, instruction, hook, bridge = OPENINGS[name]
    _, _, title, detail = original[1]
    return [("intro", hook, heading, instruction), (original[1][0], bridge, title, detail), *original[2:]]


class ProblemOpening(lessons.Classroom):
    def opening(self, heading, detail):
        heading, tex, detail, _, _ = OPENINGS[self.name]
        self.remove(self.top_panel)
        plate = shared.panel(2.45, 2.12)
        problem = shared.formula(tex, max_width=6.12, size=81, color=WHITE)
        if problem.height > 1.49:
            problem.scale_to_fit_height(1.49)
        problem.move_to(plate)
        return VGroup(
            plate, problem,
            shared.label("RETO DE ADMISIÓN", 25, CYAN).move_to([X, 6.72, 0]),
            shared.label(heading, 44, WHITE).move_to([X, 4.73, 0]),
            shared.label(detail, 31, GOLD).move_to([X, 0.53, 0]),
        )

    def title_math(self, tex):
        if self.eq is None:
            self.add(self.top_panel)
            if self.name == "01-parabola":
                original = shared.formula(r"\text{Reto: }(x-3)^2-4=0", size=28, color=CYAN)
                self.add(original.move_to([X, 6.73, 0]))
        super().title_math(tex)


def words_only(text):
    return re.findall(r"\w+", text.casefold())


class AbsoluteProblem(lessons.Classroom):
    def construct(self):
        self.background = Rectangle(width=9, height=16, fill_color=INK, fill_opacity=1,
                                    stroke_width=0)
        self.add(self.background)
        self.voice_cues = []
        self.art = VGroup()
        self.card_group = None
        self.badge = shared.label("RETO DE ADMISIÓN", 24, CYAN).move_to([X, 6.77, 0])
        self.target = MathTex("y=", r"\big|", "x^2-4", r"\big|", color=WHITE)
        self.target.scale_to_fit_width(5.58).move_to([X, 5.62, 0])
        self.target[1].set_color(GOLD)
        self.target[3].set_color(GOLD)
        self.add(shared.panel(5.62, 1.44), self.badge, self.target)
        self.hook = VGroup(
            shared.label("¿Cómo la graficarías?", 44).move_to([X, 2.92, 0]),
            shared.label("Sin hacer una tabla larga", 31, GOLD).move_to([X, 1.83, 0]),
        )
        self.add(self.hook)
        actions = {
            "bars": self.show_bars, "inside": self.plot_inside, "negative": self.negative_point,
            "reflect_point": self.reflect_point, "positive": self.positive_point,
            "zeros": self.zeros, "region": self.region, "flip": self.flip,
            "done": self.final_graph, "check": self.question, "answer": self.answer,
            "summary": self.summary,
        }
        timing = {}
        for (step, _, heading, detail), (path, duration, words) in zip(ABS_BEATS, self.clips, strict=True):
            self.start = self.time
            self.words = words
            offset = self.start + 0.08
            timing[step] = offset
            self.voice_cues.append((offset, path, words))
            self.cues.extend(shared.caption_cues(words, offset))
            if step not in ("goal", "outro"):
                if self.card_group is not None:
                    self.remove(self.card_group)
                self.card_group = self.teaching_card(heading, detail)
                self.add(self.card_group)
                actions[step]()
            if step == "outro":
                self.outro()
            hold = 1.7 if step == "check" else 0.21
            self.wait(max(1 / config.frame_rate, duration + hold - (self.time - self.start)))
        chapters = self.clips[0][0].parent / "chapters.json"
        chapters.write_text(json.dumps(timing, indent=2), encoding="utf-8")

    def teaching_card(self, title, detail):
        parts = VGroup(
            shared.panel(-3.45, 3.4),
            shared.label(title, 33, WHITE, width=6.35).move_to([X, -2.45, 0]),
            Line([X-3.16, -3.88, 0], [X+3.16, -3.88, 0], color="#596882", stroke_width=1.4),
        )
        if detail:
            notation = shared.formula(detail[1:], size=51, max_width=6.30)
            if notation.height > 0.9:
                notation.scale_to_fit_height(0.9)
            notation.move_to([X, -3.25, 0])
            parts.add(notation)
        return parts

    def at(self, phrase):
        cue = words_only(phrase)
        spoken = [words_only(word[2]) for word in self.words]
        for i in range(len(spoken) - len(cue) + 1):
            if spoken[i:i + len(cue)] == [[part] for part in cue]:
                left = self.start + 0.08 + self.words[i][0] - self.time
                if left >= 1 / config.frame_rate:
                    self.wait(left)
                return
        raise ValueError(f"Missing voice cue {phrase!r}")

    def stage(self, title, color=CYAN):
        badge = shared.label(title, 24, color).move_to(self.badge)
        self.remove(self.badge)
        self.badge = badge
        self.add(badge)

    def show_bars(self):
        self.at("estas dos barras doradas")
        self.play(
            FadeOut(self.hook, shift=DOWN * 0.12),
            Indicate(self.target[1], color=GOLD, scale_factor=1.25),
            Indicate(self.target[3], color=GOLD, scale_factor=1.25),
            run_time=0.65,
        )
        arrows = VGroup(*[
            Arrow(self.target[i].get_bottom() + DOWN * 0.78, self.target[i].get_bottom() + DOWN * 0.15,
                  color=GOLD, stroke_width=4, buff=0.0)
            for i in (1, 3)
        ])
        self.inside_hint = VGroup(
            arrows,
            shared.label("Las barras encierran toda la expresión", 30).move_to([X, 2.98, 0]),
        )
        self.add(self.inside_hint)
        self.at("encierran equis")
        self.play(Indicate(self.target[2], color=CYAN, scale_factor=1.055), run_time=0.65)

    def plot_inside(self):
        self.stage("OBJETIVO  ·  GRAFICAR ESTA FUNCIÓN")
        self.remove(self.inside_hint)
        ax = Axes(x_range=[-3.2, 3.2, 1], y_range=[-5, 6, 1],
                  x_length=6.12, y_length=4.76, tips=False,
                  axis_config={"color": "#7485A5", "stroke_width": 2})
        self.ax = ax.move_to([X-0.06, 1.49, 0])
        floor = Line(ax.c2p(-3.2, 0), ax.c2p(3.2, 0), color="#AFE3FF", stroke_width=3)
        label_x = shared.formula("x", size=26, color=WHITE).next_to(floor, RIGHT, buff=0.11)
        label_y = shared.formula("y", size=26, color=WHITE).next_to(ax.c2p(0, 6), LEFT, buff=0.12)
        numbers = VGroup(*[
            shared.formula(str(i), size=24, color="#C6D5E8").next_to(ax.c2p(i, 0), DOWN, buff=0.13)
            for i in (-3, -2, -1, 1, 2, 3)
        ], *[
            shared.formula(str(i), size=24, color="#C6D5E8").next_to(ax.c2p(0, i), LEFT, buff=0.16)
            for i in (-4, -2, 2, 4)
        ])
        self.curve_caption = shared.formula(r"\text{Dibujo auxiliar: }g(x)=x^2-4",
                                            size=29, color=CYAN).move_to([X, 4.21, 0])
        self.show(ax, floor, numbers, label_x, label_y, self.curve_caption)
        self.raw_curve = self.plot(lambda x: x*x-4, [-3.13, 3.13])
        self.at("es la parábola normal")
        self.play(Create(self.raw_curve), run_time=0.72)
        self.show(self.raw_curve)

    def negative_point(self):
        self.at("da menos cuatro")
        self.negative = self.point(0, -4, "(0,-4)", RIGHT, VIOLET)
        self.reveal(self.negative)

    def reflect_point(self):
        self.at("es cuatro")
        origin = self.ax.c2p(0, -4)
        target = self.ax.c2p(0, 4)
        self.arrow = Arrow(origin, target, buff=0.13, color=GOLD, stroke_width=4)
        self.ghost = self.point(0, 4, "(0,4)", RIGHT, GOLD)
        self.play(Create(self.arrow), run_time=0.80)
        self.reveal(self.ghost)
        self.show(self.arrow)

    def positive_point(self):
        self.at("da cinco")
        self.positive = self.point(3, 5, "(3,5)", LEFT, CYAN)
        self.reveal(self.positive)

    def zeros(self):
        self.at("menos dos y en dos")
        self.zeros_mark = VGroup(*[self.point(x, 0, None, color=GOLD) for x in (-2, 2)])
        self.reveal(self.zeros_mark)

    def region(self):
        self.art.remove(self.arrow, self.ghost, self.negative, self.positive)
        self.at("arco violeta")
        self.art.remove(self.raw_curve)
        left = self.plot(lambda x: x*x-4, [-3.13, -2])
        right = self.plot(lambda x: x*x-4, [2, 3.13])
        self.mid = self.plot(lambda x: x*x-4, [-2, 2], VIOLET)
        self.show(left, right, self.mid)
        self.play(Indicate(self.mid, color=VIOLET, scale_factor=1), run_time=0.5)

    def flip(self):
        self.at("solo el arco violeta")
        self.art.remove(self.mid)
        # A single fold factor makes every point keep its x-coordinate.
        factor = ValueTracker(1)
        moving = always_redraw(lambda: self.plot(
            lambda x: factor.get_value() * (x*x-4), [-2, 2], VIOLET,
        ))
        self.add(moving)
        self.play(factor.animate.set_value(-1), run_time=1.7)
        self.remove(moving)
        self.show(self.plot(lambda x: 4-x*x, [-2, 2], VIOLET))
        self.art.remove(self.curve_caption)
        self.show(shared.label("Gráfica pedida", 25, GOLD).move_to([X, 4.21, 0]))

    def final_graph(self):
        self.stage("GRÁFICA TERMINADA", GOLD)
        self.at("el centro quedó")
        self.reveal(self.point(0, 4, "(0,4)", RIGHT))

    def question(self):
        self.at("línea a altura tres")
        self.horizontal(3, -3.14, 3.14)

    def answer(self):
        self.at("cuatro")
        intersections = VGroup(*[Dot(self.ax.c2p(x, 3), radius=0.10, color=GOLD)
                                 for x in (-7**0.5, -1, 1, 7**0.5)])
        self.reveal(intersections)
        self.reveal(VGroup(*[
            DashedLine(self.ax.c2p(x, 0), self.ax.c2p(x, 3), color=GOLD, stroke_width=2)
            for x in (-7**0.5, -1, 1, 7**0.5)
        ]))

    def summary(self):
        self.stage("CONSERVA EL EJE X COMO REFERENCIA")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", choices=lessons.EPISODES)
    args = parser.parse_args()
    name = args.episode
    original = lessons.EPISODES[name]
    beats = ABS_BEATS if name == ABSOLUTE else replace_opening(name, original)
    shared.EPISODES = {name: [(spoken, heading, detail) for _, spoken, heading, detail in beats]}
    work = OUTPUT / "_produccion" / (f"{name}-reto" if name == "01-parabola" else name)
    work.mkdir(parents=True, exist_ok=True)
    for index, (_, spoken, _, _) in enumerate(beats):
        if index >= len(original) or spoken != original[index][1]:
            continue
        for suffix in ("mp3", "json"):
            source = lessons.ROOT / "_produccion" / name / f"{index:02d}.{suffix}"
            dest = work / source.name
            if source.is_file() and not dest.exists():
                shutil.copyfile(source, dest)
    clips = asyncio.run(shared.narration(name, work, rate="+0%"))
    scene = AbsoluteProblem if name == ABSOLUTE else ProblemOpening
    lessons.publish(name, clips, work, scene_class=scene, destination=OUTPUT)


if __name__ == "__main__":
    main()
