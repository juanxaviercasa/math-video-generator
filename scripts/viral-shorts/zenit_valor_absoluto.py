"""Worked pre-university lesson on graphing the absolute value of a function."""

import argparse
import asyncio

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, DashedLine, Dot, FadeIn, FadeOut, Flash,
    Line, Rectangle, VGroup, ValueTracker, always_redraw, config, Create,
)

import zenit_pilots as shared
from zenit_preuniversitario import Lesson


EPISODE = "02-valor-absoluto"
BEATS = [
    ("¿Uve o doble uve? Esa pregunta se decide mirando qué parte de la gráfica queda bajo el eje.", "¿UVE O DOBLE UVE?", "LA CLAVE ESTÁ EN EL EJE X"),
    ("Antes de mover una curva, mueve un punto. En la recta equis menos dos, cuando equis vale cero, la altura es menos dos.", "Lee un punto de la recta", r"$(0,-2)"),
    ("El valor absoluto actúa sobre esa altura. Menos dos se convierte en dos. La equis vale cero antes y después. Mira el recorrido vertical.", "El punto sube", r"$(0,-2)\longrightarrow(0,2)"),
    ("Prueba con equis igual a cuatro. La altura ya es dos. Su valor absoluto sigue siendo dos. El punto se queda donde estaba.", "Una altura positiva se conserva", r"$(4,2)\longrightarrow(4,2)"),
    ("Y si equis vale dos, la altura es cero. El cero tampoco se mueve. Por eso las dos gráficas cruzan o tocan el eje en los mismos puntos.", "Los ceros quedan fijos", r"$(2,0)\longrightarrow(2,0)"),
    ("Junta los tres casos. Arriba y sobre el eje, conserva la altura. Abajo, cámbiale el signo. Tienes todo lo que necesitas para graficar.", "La regla para cualquier función", r"$|g(x)|=\begin{cases}g(x)&g(x)\geq 0\\-g(x)&g(x)<0\end{cases}"),
    ("Ahora sí: aplica la regla punto por punto. Toda la parte violeta estaba debajo. Se refleja hacia arriba. El lado turquesa se queda quieto.", "Refleja el tramo negativo", r"$y=|x-2|"),
    ("Esa es la uve. El vértice queda en dos. Si te piden dónde la altura vale tres, dibuja esta horizontal. Léela con calma: menos uno a la izquierda y cinco a la derecha.", "Lee los dos cortes", r"$|x-2|=3\quad\Rightarrow\quad x=-1,\;5"),
    ("Ojo con el orden de las barras. Si escribes valor absoluto de equis, y luego restas dos, has cambiado el ejercicio. Pon equis igual a cero y compáralos.", "Las barras cambian la operación", r"$|x-2|\qquad |x|-2"),
    ("En el primero, haces valor absoluto de menos dos y sale dos. En el segundo, haces valor absoluto de cero y recién restas dos. Sale menos dos.", "Comprueba con equis igual a cero", r"$|0-2|=2\qquad |0|-2=-2"),
    ("Vamos a otra gráfica. En equis al cuadrado más uno, la altura mínima es uno. Piensa qué parte queda debajo del eje.", "Caso: toda la gráfica arriba", r"$g(x)=x^2+1"),
    ("Ninguna. El valor absoluto deja toda la parábola igual. Fíjate en el vértice: sigue a una unidad por encima del eje.", "La gráfica se conserva", r"$|x^2+1|=x^2+1"),
    ("Invierte ahora el ejemplo. Menos equis al cuadrado menos uno tiene su punto más alto en menos uno. Hasta ese punto queda debajo.", "Caso: toda la gráfica abajo", r"$g(x)=-x^2-1"),
    ("Aquí se refleja la parábola entera. El punto que estaba más arriba se convierte en el nuevo punto más bajo. Ambas alturas están a una unidad del eje.", "Se refleja toda la parábola", r"$|-x^2-1|=x^2+1"),
    ("Último caso: equis al cuadrado menos cuatro. Antes de voltear nada, busca dónde vale cero. Sale en menos dos y dos.", "Caso: la curva cambia de signo", r"$g(x)=x^2-4"),
    ("Entre menos dos y dos, la parábola baja del eje. En el centro, la altura vale menos cuatro. Por fuera de esos ceros, las dos ramas están arriba.", "Localiza el tramo negativo", r"$-2<x<2\quad\Rightarrow\quad g(x)<0"),
    ("Levanta solo el tramo violeta. Los dos ceros se quedan fijos. El centro pasa de menos cuatro a cuatro. Así aparece la doble uve.", "El centro se refleja", r"$|0^2-4|=4"),
    ("Ahora, reto de simulacro. Si la altura es tres, cuenta los cruces de esa horizontal con la doble uve. Tómate un momento.", "¿Cuántas soluciones hay?", r"$|x^2-4|=3"),
    ("Son cuatro. En las ramas de fuera, equis al cuadrado vale siete. En el tramo que reflejaste, cuatro menos equis al cuadrado vale tres, así que equis al cuadrado vale uno.", "Un par por cada rama de la ecuación", r"$x^2=7\qquad x^2=1"),
    ("Las respuestas son menos raíz de siete, menos uno, uno y raíz de siete. La gráfica te ayudó a saber cuántas buscar antes de hacer las cuentas.", "Cuatro cortes, cuatro soluciones", r"$x=-\sqrt7,\;-1,\;1,\;\sqrt7"),
    ("Guarda el método para tu simulacro: dibuja la función interior, ubica sus ceros y refleja cada tramo que quede debajo del eje equis.", "Dibuja · Ubica · Refleja", "Guárdalo para tu simulacro"),
]

PURPLE = "#CDAAFF"


class AbsoluteValueLesson(Lesson):
    def construct(self):
        self.background = Rectangle(width=9, height=16, stroke_width=0,
                                    fill_color="#171427", fill_opacity=1)
        self.equation = shared.formula(r"g(x)=x-2").move_to([shared.X, 5.62, 0])
        self.add(self.background, shared.panel(5.62, 1.44), self.equation)
        intro = self.photo_shot(*BEATS[0][1:])
        intro[0].clear_updaters()
        self.add(intro)
        self.art = VGroup()
        visual_steps = {
            1: self.show_start_point, 2: self.move_point, 3: self.keep_positive,
            4: self.keep_zero, 6: self.fold_line, 7: self.solve_line,
            8: self.compare_bars, 9: self.evaluate_bars, 10: self.start_upward,
            11: self.keep_upward, 12: self.start_downward, 13: self.flip_downward,
            14: self.start_middle, 15: self.mark_middle, 16: self.flip_middle,
            17: self.draw_challenge, 18: self.count_challenge, 19: self.label_challenge,
        }
        for index, ((_, heading, detail), (audio, duration, words)) in enumerate(
            zip(BEATS, self.clips, strict=True)
        ):
            start = self.time
            self.add_sound(str(audio), time_offset=0.07)
            self.cues.extend(shared.caption_cues(words, start + 0.07))
            if index == 0:
                self.wait(2.15)
                self.play(FadeOut(intro, shift=LEFT * 0.24), run_time=0.32)
                self.start_line()
            if 0 < index < len(BEATS) - 1:
                if index > 1:
                    self.remove(card)
                card = self.card(heading, detail)
                self.add(card)
                if index in visual_steps:
                    visual_steps[index]()
            if index == len(BEATS) - 1:
                self.outro()
            if index in (0, 2, 6, 8, 10, 13, 16, 19, 20):
                self.hits.append((index, start))
            # Give the viewer an extra pause after the challenge is fully posed.
            hold = 1.35 if index == 17 else 0.16
            self.wait(max(1 / config.frame_rate, duration + hold - (self.time - start)))

    def clear_art(self):
        if self.art.submobjects:
            self.play(FadeOut(self.art), run_time=0.32)
        self.art = VGroup()

    def display(self, *objects):
        self.art.add(*objects)
        self.add(self.art)

    def use_axes(self, x_range):
        self.ax = self.axes(x_range, [-5, 5, 1])
        mirror = Line(self.ax.c2p(x_range[0], 0), self.ax.c2p(x_range[1], 0),
                      color=shared.GOLD, stroke_width=3)
        tag = shared.formula("y=0", size=23).next_to(
            self.ax.c2p(x_range[1] - 0.5, 0), DOWN, buff=0.16)
        self.display(self.ax, mirror, tag)

    def point(self, x, y, tag, *, direction=UP, color=shared.GOLD):
        position = self.ax.c2p(x, y)
        mark = shared.formula(tag, size=25, color=color)
        mark.next_to(position, direction, buff=0.14)
        return VGroup(Dot(position, radius=0.10, color=color), mark)

    def start_line(self):
        self.use_axes([-3, 6, 1])
        self.fold = ValueTracker(1)
        self.negative = always_redraw(lambda: self.ax.plot(
            lambda x: self.fold.get_value() * (x - 2), x_range=[-3, 2],
            color=PURPLE, stroke_width=6,
        ))
        positive = self.ax.plot(lambda x: x - 2, x_range=[2, 6],
                                color=shared.CYAN, stroke_width=6)
        self.start_point = self.point(0, -2, "(0,-2)", direction=DOWN, color=PURPLE)
        self.display(self.negative, positive)

    def show_start_point(self):
        self.play(FadeIn(self.start_point), run_time=0.44)
        self.display(self.start_point)

    def move_point(self):
        original = self.ax.c2p(0, -2)
        destination = self.ax.c2p(0, 2)
        self.trace = Arrow(original, destination, buff=0.1, color=shared.GOLD, stroke_width=5)
        self.reflected_point = self.point(0, 2, "(0,2)")
        self.play(Create(self.trace), run_time=1.0)
        self.play(FadeIn(self.reflected_point), Flash(destination, color=shared.GOLD), run_time=0.55)
        self.display(self.trace, self.reflected_point)

    def keep_positive(self):
        point = self.point(4, 2, "(4,2)", color=shared.CYAN)
        self.play(FadeIn(point), run_time=0.45)
        self.display(point)

    def keep_zero(self):
        point = self.point(2, 0, "(2,0)", direction=DOWN)
        self.play(FadeIn(point), Flash(self.ax.c2p(2, 0), color=shared.GOLD), run_time=0.48)
        self.display(point)

    def fold_line(self):
        self.art.remove(self.start_point, self.trace)
        self.change_equation(r"y=|x-2|")
        self.play(self.fold.animate.set_value(-1), run_time=1.8)

    def solve_line(self):
        level = Line(self.ax.c2p(-3, 3), self.ax.c2p(6, 3), color=shared.GOLD, stroke_width=3)
        level_label = shared.formula("y=3", size=23).next_to(
            self.ax.c2p(5.45, 3), UP, buff=0.13)
        self.play(Create(level), FadeIn(level_label), run_time=0.65)
        self.wait(1.0)
        hits = VGroup(self.point(-1, 3, "-1"), self.point(5, 3, "5"))
        self.play(FadeIn(hits), run_time=0.45)
        self.display(level, level_label, hits)

    def compare_bars(self):
        self.clear_art()
        self.change_equation(r"|x-2|\qquad |x|-2")
        left = shared.formula(r"|x-2|", size=63).move_to([-1.8, 2.2, 0])
        right = shared.formula(r"|x|-2", size=63, color=shared.CYAN).move_to([1.45, 2.2, 0])
        self.display(left, right, shared.formula("x=0", size=53).move_to([shared.X, 0.55, 0]))

    def evaluate_bars(self):
        answers = VGroup(
            shared.formula(r"|0-2|=2", size=47).move_to([-1.8, 0.55, 0]),
            shared.formula(r"|0|-2=-2", size=47, color=shared.CYAN).move_to([1.45, 0.55, 0]),
        )
        self.art.remove(self.art[-1])
        self.play(FadeIn(answers[0], shift=UP * 0.2), run_time=0.45)
        self.wait(0.65)
        self.play(FadeIn(answers[1], shift=UP * 0.2), run_time=0.45)
        self.display(answers)

    def start_upward(self):
        self.clear_art()
        self.change_equation(r"g(x)=x^2+1")
        self.use_axes([-3, 3, 1])
        curve = self.ax.plot(lambda x: x * x + 1, x_range=[-1.98, 1.98],
                             color=shared.CYAN, stroke_width=6)
        self.play(Create(curve), run_time=0.70)
        self.display(curve)

    def keep_upward(self):
        self.change_equation(r"y=x^2+1")
        self.mark_minimum()

    def mark_minimum(self):
        mark = self.point(0, 1, "(0,1)", direction=RIGHT)
        self.play(FadeIn(mark), run_time=0.42)
        self.display(mark)

    def start_downward(self):
        self.clear_art()
        self.change_equation(r"g(x)=-x^2-1")
        self.use_axes([-3, 3, 1])
        self.fold = ValueTracker(1)
        curve = always_redraw(lambda: self.ax.plot(
            lambda x: self.fold.get_value() * (-x * x - 1), x_range=[-1.98, 1.98],
            color=PURPLE, stroke_width=6,
        ))
        self.high_point = self.point(0, -1, "(0,-1)", direction=RIGHT, color=PURPLE)
        self.display(curve, self.high_point)

    def flip_downward(self):
        self.art.remove(self.high_point)
        self.change_equation(r"y=|-x^2-1|")
        self.play(self.fold.animate.set_value(-1), run_time=1.7)
        self.mark_minimum()

    def start_middle(self):
        self.clear_art()
        self.change_equation(r"g(x)=x^2-4")
        self.use_axes([-3, 3, 1])
        self.fold = ValueTracker(1)
        interior = always_redraw(lambda: self.ax.plot(
            lambda x: self.fold.get_value() * (x * x - 4), x_range=[-2, 2],
            color=PURPLE, stroke_width=6,
        ))
        outside = VGroup(*[
            self.ax.plot(lambda x: x*x-4, x_range=bounds,
                         color=shared.CYAN, stroke_width=6)
            for bounds in ((-2.95, -2), (2, 2.95))
        ])
        zeros = VGroup(self.point(-2, 0, "-2", direction=DOWN),
                       self.point(2, 0, "2", direction=DOWN))
        self.play(Create(outside), FadeIn(interior), FadeIn(zeros), run_time=0.85)
        self.display(interior, outside, zeros)

    def mark_middle(self):
        self.middle = self.point(0, -4, "(0,-4)", direction=RIGHT, color=PURPLE)
        self.play(FadeIn(self.middle), run_time=0.45)
        self.display(self.middle)

    def flip_middle(self):
        self.art.remove(self.middle)
        self.change_equation(r"y=|x^2-4|")
        self.play(self.fold.animate.set_value(-1), run_time=1.85)
        peak = self.point(0, 4, "(0,4)", direction=RIGHT)
        self.play(FadeIn(peak), Flash(self.ax.c2p(0, 4), color=shared.GOLD), run_time=0.50)
        self.display(peak)

    def draw_challenge(self):
        level = Line(self.ax.c2p(-3, 3), self.ax.c2p(3, 3), color=shared.GOLD, stroke_width=3)
        caption = shared.formula("y=3", size=23).next_to(
            self.ax.c2p(2.85, 3), DOWN, buff=0.18).shift(LEFT * 0.24)
        self.play(Create(level), FadeIn(caption), run_time=0.65)
        self.display(level, caption)

    def count_challenge(self):
        self.roots = [-7**0.5, -1, 1, 7**0.5]
        dots = VGroup(*[
            Dot(self.ax.c2p(x, 3), color=shared.GOLD, radius=0.10) for x in self.roots
        ])
        self.play(FadeIn(dots), run_time=0.57)
        self.display(dots)
        projections = VGroup(*[
            DashedLine(self.ax.c2p(x, 3), self.ax.c2p(x, 0), color=shared.GOLD)
            for x in self.roots
        ])
        self.play(Create(projections), run_time=0.72)
        self.display(projections)

    def label_challenge(self):
        marks = VGroup(*[
            shared.formula(text, size=24).next_to(self.ax.c2p(x, 3), UP, buff=0.13)
            for x, text in zip(self.roots, (r"-\sqrt7", "-1", "1", r"\sqrt7"), strict=True)
        ])
        self.play(FadeIn(marks, shift=UP * 0.16), run_time=0.50)
        self.display(marks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--narration-only", action="store_true")
    args = parser.parse_args()
    shared.STILLS = shared.ROOT / "output" / "zenit-edicion-cinematica" / "_produccion" / "escenas"
    shared.OUTPUT = shared.ROOT / "output" / "zenit-valor-absoluto-por-casos"
    shared.EPISODES = {EPISODE: BEATS}
    if args.narration_only:
        work = shared.OUTPUT / "_produccion" / EPISODE
        work.mkdir(parents=True, exist_ok=True)
        asyncio.run(shared.narration(EPISODE, work, rate="+0%"))
    else:
        shared.render(EPISODE, scene_class=AbsoluteValueLesson, rate="+0%")


if __name__ == "__main__":
    main()
