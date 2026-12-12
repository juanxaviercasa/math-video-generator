"""Render the four worked Zénit lessons with a separately verified voice track."""

import argparse
import asyncio
import json
import subprocess
import wave

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Axes, Create, DashedLine, Dot, FadeIn, FadeOut,
    Line, Rectangle, ReplacementTransform, VGroup, config, tempconfig,
)

import zenit_pilots as shared
from zenit_preuniversitario import Lesson


ROOT = shared.ROOT / "output" / "zenit-clases-finales"
CYAN, GOLD, WHITE = shared.CYAN, shared.GOLD, shared.WHITE
PURPLE = "#E2B3FF"
X = shared.X

# Each row is a visual cue, one spoken idea, and its on-screen support.
EPISODES = {
    "01-parabola": [
        ("intro", "¿Dos raíces o ninguna? Mira el punto más bajo.", "¿DOS RAÍCES O NINGUNA?", "Busca el punto más bajo"),
        ("base", "En un simulacro, puedes contar raíces mirando los cortes con el eje equis. En ese eje la altura siempre es cero.", "¿Qué cuenta como raíz?", r"$y=0"),
        ("vertex", "En esta parábola, cuando equis vale tres, el cuadrado vale cero. Por eso el punto más bajo es tres coma dos.", "Empieza por el vértice", r"$(3-3)^2+2=2"),
        ("above", "El resto de la curva está todavía más arriba. Ningún punto alcanza altura cero.", "El vértice está arriba", r"$(x-3)^2+2\geq 2"),
        ("touch", "Cambia el más dos por cero. El vértice baja justo hasta el eje.", "El vértice toca el eje", r"$y=(x-3)^2"),
        ("double", "Solo equis igual a tres hace que ese cuadrado valga cero. Es una sola solución real distinta, aunque sea una raíz doble.", "Un punto de contacto", r"$x=3"),
        ("below", "Ahora resta cuatro. El vértice queda abajo y las dos ramas suben. Mira cómo cada rama cruza el eje.", "El vértice está abajo", r"$y=(x-3)^2-4"),
        ("square", "Para que la altura sea cero, el cuadrado tiene que compensar el menos cuatro. Entonces el cuadrado vale cuatro.", "Busca altura cero", r"$(x-3)^2=4"),
        ("distance", "Eso significa que equis queda a dos pasos del tres. Puedes avanzar dos a la izquierda o dos a la derecha.", "Cuenta a los dos lados", r"$x=3\pm2"),
        ("marks", "A la izquierda llegas a uno. A la derecha, a cinco. Ahora puedes leer los dos cortes sin desarrollar el cuadrado.", "Dos raíces distintas", r"$x=1\qquad x=5"),
        ("quiz", "Tu turno. Si cambiamos el menos cuatro por menos nueve, ¿a qué distancia del tres quedan los cortes?", "Reto de simulacro", r"$(x-3)^2-9=0"),
        ("answer", "Tres pasos a cada lado. Tres menos tres da cero. Tres más tres da seis.", "Comprueba tu respuesta", r"$x=0\qquad x=6"),
        ("outro", "Guarda el método para el próximo simulacro: ubica el vértice, mira el eje y cuenta los cortes.", "Ubica el vértice", "Guárdalo para tu simulacro"),
    ],
    "02-valor-absoluto": [
        ("intro", "¿Por qué aquí sale una uve y aquí una doble uve?", "¿V O W?", "La respuesta está en el eje X"),
        ("base", "Para graficar valor absoluto, empieza quitando las barras solo para dibujar la función interior. Aquí queda una recta: equis menos dos.", "Paso 1 · Dibuja la función interior", r"$g(x)=x-2"),
        ("negative", "Escoge equis igual a cero. Sustituye en la recta: cero menos dos da menos dos. Por eso este punto está debajo del eje.", "Lee las coordenadas", r"$g(0)=-2"),
        ("mirror", "Ahora pon las barras. El valor absoluto toma la altura menos dos y la convierte en más dos. La equis sigue siendo cero.", "Solo cambia la altura", r"$(0,-2)\longrightarrow(0,2)"),
        ("positive", "Prueba equis igual a cuatro. La altura ya es positiva: vale dos. El punto se queda en el mismo sitio.", "Si está arriba, se queda", r"$g(4)=2\qquad |g(4)|=2"),
        ("zero", "¿Y el punto sobre el eje? En equis igual a dos, la altura es cero. Como el valor absoluto de cero es cero, queda fijo.", "Paso 2 · Marca el cero", r"$g(2)=0"),
        ("fold", "Haz lo mismo con todos los puntos. El tramo violeta se refleja hacia arriba. El turquesa se queda fijo. Así aparece la uve.", "Paso 3 · Refleja lo negativo", r"$y=|x-2|"),
        ("compare", "Ojo con el orden. Valor absoluto de equis menos dos, y valor absoluto de equis seguido de menos dos, son ejercicios distintos. Compruébalo con equis igual a cero.", "Mira qué encierran las barras", r"$|x-2|\qquad |x|-2"),
        ("compare_answer", "Dentro de las barras, cero menos dos se convierte en más dos. Si el menos dos está fuera, el resultado queda en menos dos.", "Sustituye el mismo valor", r"$|0-2|=2\qquad |0|-2=-2"),
        ("above", "Si toda la función está arriba, no hay nada que reflejar. En equis al cuadrado más uno, hasta el punto más bajo vale uno.", "Caso A · Toda arriba", r"$|x^2+1|=x^2+1"),
        ("below", "Si toda la función está abajo, se refleja completa. Esta parábola abre hacia abajo. Su punto más alto está a una unidad por debajo del eje.", "Caso B · Toda abajo", r"$g(x)=-x^2-1"),
        ("below_fold", "Al reflejarla, ese punto queda una unidad por encima. Ahora la parábola abre hacia arriba.", "Se refleja completa", r"$|-x^2-1|=x^2+1"),
        ("mixed", "Si la función cruza el eje, trabaja por tramos. En equis al cuadrado menos cuatro, los ceros están en menos dos y dos.", "Caso C · Cambia de signo", r"$x^2-4=0\quad\Rightarrow\quad x=\pm2"),
        ("mixed_center", "Para saber qué lado reflejar, prueba equis igual a cero. Da menos cuatro. El tramo entre los dos ceros es el que está debajo.", "Prueba un punto entre los ceros", r"$g(0)=-4"),
        ("mixed_fold", "Refleja solo ese tramo. Ahora el centro tiene altura cuatro. Las ramas de fuera y los ceros permanecen donde estaban. Esa es la doble uve.", "Solo sube el tramo violeta", r"$y=|x^2-4|"),
        ("quiz", "En el simulacro te piden que esta altura sea tres. Traza una horizontal y cuenta los cruces. Hazlo antes de escuchar la respuesta.", "Reto · Cuenta los cruces", r"$|x^2-4|=3"),
        ("hits", "Hay cuatro. Las ramas de fuera cumplen equis al cuadrado igual a siete. El tramo reflejado cumple cuatro menos equis al cuadrado igual a tres.", "Dos cortes fuera y dos dentro", r"$x^2=7\qquad x^2=1"),
        ("answer", "Las soluciones interiores son menos uno y uno. Las exteriores son menos raíz de siete y raíz de siete.", "Lee las cuatro soluciones", r"$-\sqrt7,\quad-1,\quad1,\quad\sqrt7"),
        ("outro", "Guarda estos tres pasos: dibuja lo de dentro, marca los ceros y refleja lo que queda debajo del eje.", "Dibuja · Marca · Refleja", "Guárdalo para tu simulacro"),
    ],
    "03-sodio-potasio": [
        ("intro", "¿Potasio o neón? Las dos opciones pueden aparecer en admisión.", "¿POTASIO O NEÓN?", "Fíjate en qué pregunta el examen"),
        ("neutrals", "Primera pregunta: ¿qué átomo se comporta de manera parecida al sodio? Para responder, mira cuántos electrones ocupan la última capa.", "Pregunta 1 · Parecido químico", "Compara las capas exteriores"),
        ("sodium", "El sodio neutro tiene once electrones. Dos van en la primera capa, ocho en la segunda y queda uno en la última. Es el punto dorado.", "Sodio neutro · 11 electrones", r"$2+8+1=11"),
        ("potassium", "El potasio neutro tiene diecinueve. Al repartirlos quedan dos, ocho, ocho y uno. Mira la última capa: también tiene un electrón.", "Potasio neutro · 19 electrones", r"$2+8+8+1=19"),
        ("compare", "Los dos tienen un electrón en la capa exterior. Por eso los dos están en el grupo uno y suelen formar iones con carga más uno.", "Sodio y potasio · Grupo 1", "Un electrón exterior en cada átomo"),
        ("charge", "Segunda pregunta: ¿qué átomo tiene tantos electrones como el ion sodio? El signo más indica que el sodio perdió un electrón. Sus protones siguen siendo once.", "Pregunta 2 · Número de electrones", r"$\mathrm{Na}\longrightarrow\mathrm{Na}^{+}+e^{-}"),
        ("lose", "Saca ese punto dorado. De los once electrones quedan diez. Ahora sobran once cargas positivas frente a diez negativas: la carga neta es más uno.", "Cuenta después de perder uno", r"$11-10=+1"),
        ("neon", "El neón neutro también tiene diez electrones: dos en la primera capa y ocho en la segunda. Por eso el ion sodio y el neón son isoelectrónicos.", "Mismo número de electrones", r"$N_e(\mathrm{Na}^{+})=N_e(\mathrm{Ne})=10"),
        ("summary", "Si te preguntan por parecido químico del sodio neutro, elige potasio. Si te preguntan por electrones del ion sodio, elige neón.", "La palabra clave decide", "Parecido químico ≠ igual número de electrones"),
        ("quiz", "Ahora tú. El potasio neutro tiene diecinueve electrones. Si el enunciado dice ion potasio positivo, ¿cuántos quedan?", "Reto de simulacro", r"$\mathrm{K}^{+}"),
        ("answer", "Dieciocho. Coincide con el argón neutro. Primero lee la carga; después cuenta los electrones.", "Potasio ionizado y argón", r"$N_e(\mathrm{K}^{+})=N_e(\mathrm{Ar})=18"),
        ("outro", "Comprueba los elementos en la tabla interactiva de mi bio.", "Comprueba en la tabla", "Tabla interactiva en la bio"),
    ],
    "04-infinitas-mitades": [
        ("intro", "Si siempre queda un hueco, ¿cómo puede dar uno?", "SIEMPRE QUEDA UN HUECO", "¿CÓMO PUEDE DAR UNO?"),
        ("whole", "Imagina que este rectángulo es una unidad. La pregunta es cuánto acumulas si pintas la mitad del hueco una y otra vez.", "El área total vale uno", r"$A=1"),
        ("half", "Primero partes el rectángulo en dos. Pintas una mitad y dejas la otra sin pintar.", "Después del primer paso", r"$\text{Pintado}=\frac12\qquad\text{Hueco}=\frac12"),
        ("quarter", "Ahora toma solo la mitad que quedó vacía. Pinta la mitad de ese hueco. Eso añade un cuarto del rectángulo original.", "Mitad de lo que falta", r"$\frac12\cdot\frac12=\frac14"),
        ("quarter_total", "Suma lo que está pintado: un medio más un cuarto da tres cuartos. El hueco que ves es el cuarto que falta.", "Pintado y hueco", r"$\frac34+\frac14=1"),
        ("eighth", "En el tercer paso pintas la mitad de ese cuarto. Añades un octavo. También queda un octavo de hueco.", "Después del tercer paso", r"$\text{Pintado}=\frac78\qquad\text{Hueco}=\frac18"),
        ("rest", "Cada nuevo paso divide el hueco por dos. Después de ene pasos queda uno sobre dos elevado a ene.", "El hueco se reduce", r"$\text{Hueco después de }n\text{ pasos}=\frac{1}{2^n}"),
        ("limit", "En cualquier paso individual queda algo. Si sigues sin límite, el hueco se acerca a cero. Por eso la suma infinita es uno.", "La suma se acerca a uno", r"$\lim_{n\to\infty}\left(1-\frac{1}{2^n}\right)=1"),
        ("quiz", "Ahora cambia el examen: un tercio, un noveno, un veintisieteavo. ¿También vale uno? Primero mira qué se repite.", "Nueva serie", r"$S=\frac13+\frac19+\frac1{27}+\cdots"),
        ("shift", "Multiplica cada término por tres. Un tercio se vuelve uno. Un noveno se vuelve un tercio. La misma lista reaparece después del uno.", "Desplaza los términos", r"$3S=1+S"),
        ("cancel", "Resta las dos filas. Un tercio con un tercio, un noveno con un noveno. Desaparece la parte repetida y queda dos ese igual a uno.", "Cancela los términos iguales", r"$3S-S=1"),
        ("answer", "Entonces ese vale un medio. Y la regla general es primer término entre uno menos la razón, siempre que la razón en valor absoluto sea menor que uno.", "Resultado y regla", r"$S=\frac{a_1}{1-r},\quad |r|<1"),
        ("outro", "Guarda el dibujo y la resta para tu próximo simulacro.", "Guarda los dos métodos", "Series geométricas"),
    ],
}


class Classroom(Lesson):
    def construct(self):
        self.voice_cues = []
        color = {"01": "#0A1A2B", "02": "#19132A", "03": "#0B2422", "04": "#251D16"}[self.name[:2]]
        self.background = Rectangle(width=9, height=16, fill_color=color, fill_opacity=1, stroke_width=0)
        self.add(self.background)
        self.art = VGroup()
        self.eq = None
        self.card_group = None
        self.top_panel = shared.panel(5.62, 1.44)
        self.add(self.top_panel)
        for index, ((step, _, heading, detail), (audio, duration, words)) in enumerate(
            zip(EPISODES[self.name], self.clips, strict=True)
        ):
            if step not in ("intro", "outro"):
                if self.card_group is not None:
                    self.remove(self.card_group)
                self.card_group = self.card(heading, detail)
                self.add(self.card_group)
            start = self.time
            self.voice_cues.append((start + 0.08, audio, words))
            self.cues.extend(shared.caption_cues(words, start + 0.08))
            if step == "intro":
                self.intro = self.opening(heading, detail)
                self.add(self.intro)
                self.play(self.intro[0].animate.scale(1.06), run_time=1.20)
            elif step == "outro":
                self.outro()
            else:
                if index == 1:
                    self.play(FadeOut(self.intro, shift=LEFT * 0.24), run_time=0.32)
                method = {
                    "01-parabola": self.quadratics, "02-valor-absoluto": self.absolute_graph,
                    "03-sodio-potasio": self.atoms, "04-infinitas-mitades": self.geometric_sum,
                }[self.name]
                method(step)
            hold = 1.65 if step == "quiz" else 0.23
            self.wait(max(1 / config.frame_rate, duration + hold - (self.time - start)))

    def opening(self, heading, detail):
        shot = self.photo_shot(heading, detail)
        shot[0].clear_updaters()
        return shot

    def title_math(self, tex):
        if self.eq is not None:
            self.remove(self.eq)
        self.eq = shared.formula(tex, size=54).move_to([X, 5.62, 0])
        self.add(self.eq)

    def clear(self):
        self.remove(self.art)
        self.art = VGroup()

    def show(self, *objects):
        self.art.add(*objects)
        self.add(self.art)

    def grid(self, xr, yr, xmarks, ymarks):
        self.ax = ax = Axes(x_range=xr, y_range=yr, x_length=6.1, y_length=4.25,
                            tips=False, axis_config={"color": "#7791AE", "stroke_width": 2})
        ax.move_to([X, 1.46, 0])
        xline = Line(ax.c2p(xr[0], 0), ax.c2p(xr[1], 0), color=GOLD, stroke_width=3)
        ticks = VGroup(*[
            shared.formula(str(x), size=25, color=WHITE).next_to(ax.c2p(x, 0), DOWN, buff=0.11)
            for x in xmarks
        ], *[
            shared.formula(str(y), size=25, color=WHITE).next_to(ax.c2p(0, y), LEFT, buff=0.15)
            for y in ymarks
        ])
        self.show(ax, xline, ticks)

    def plot(self, func, limits, color=CYAN):
        return self.ax.plot(func, x_range=limits, color=color, stroke_width=6)

    def point(self, x, y, text=None, direction=UP, color=GOLD):
        pos = self.ax.c2p(x, y)
        point = VGroup(Dot(pos, radius=0.10, color=color))
        if text:
            point.add(shared.formula(text, size=28, color=color).next_to(pos, direction, buff=0.14))
        return point

    def reveal(self, obj):
        self.play(FadeIn(obj, shift=UP * 0.10), run_time=0.38)
        self.show(obj)

    def animate_replacement(self, current, target, runtime=1.2):
        self.art.remove(current)
        self.add(current)
        self.play(ReplacementTransform(current, target), run_time=runtime)
        self.show(target)

    def horizontal(self, y, lo, hi):
        guide = Line(self.ax.c2p(lo, y), self.ax.c2p(hi, y), color=GOLD, stroke_width=3)
        tag = shared.formula(f"y={y}", size=24).next_to(self.ax.c2p(hi-0.45, y), UP, buff=0.13)
        self.play(Create(guide), FadeIn(tag), run_time=0.58)
        self.show(guide, tag)

    def quadratics(self, step):
        ax = getattr(self, "ax", None)
        if step == "base":
            self.grid([-0.8, 6.8, 1], [-10, 6, 2], [0, 1, 3, 5, 6], [-4, 2, 4])
            self.title_math(r"y=(x-3)^2+2")
            self.curve = self.plot(lambda x: (x-3)**2+2, [1.05, 4.95])
            self.reveal(self.curve)
        if step == "vertex":
            self.reveal(self.point(3, 2, "(3,2)", RIGHT))
        if step == "above":
            self.reveal(DashedLine(ax.c2p(3, 0), ax.c2p(3, 2), color=GOLD))
        if step in ("touch", "below", "quiz"):
            height = {"touch": 0, "below": -4, "quiz": -9}[step]
            self.clear()
            self.grid([-0.8, 6.8, 1], [-10, 6, 2], [0, 1, 3, 5, 6], [-4, 2, 4])
            radius = min(3.7, (5.8-height)**0.5)
            curve = self.plot(lambda x: (x-3)**2+height, [3-radius, 3+radius])
            self.title_math(r"y=(x-3)^2" + (str(height) if height else ""))
            if step == "touch":
                old = self.plot(lambda x: (x-3)**2+2, [1.05, 4.95])
                self.show(old)
                self.animate_replacement(old, curve)
            elif step == "below":
                old = self.plot(lambda x: (x-3)**2, [0.60, 5.40])
                self.show(old)
                self.animate_replacement(old, curve)
            else:
                self.reveal(curve)
            self.show(self.point(3, height))
        if step == "double":
            self.reveal(self.point(3, 0, "x=3", UP))
        if step == "square":
            self.reveal(DashedLine(ax.c2p(3, -4), ax.c2p(3, 0), color=GOLD))
        if step == "distance":
            arrows = VGroup(*[Arrow(ax.c2p(3, 0.65), ax.c2p(x, 0.65), buff=0.0, color=GOLD)
                             for x in (1, 5)])
            self.reveal(arrows)
        if step in ("marks", "answer"):
            self.reveal(VGroup(*[self.point(x, 0, str(x)) for x in
                                 ((1, 5) if step == "marks" else (0, 6))]))

    def absolute_graph(self, step):
        if step == "base":
            self.grid([-2.8, 5.8, 1], [-5, 5, 1], [-1, 2, 4, 5], [-4, -2, 2, 4])
            self.title_math("g(x)=x-2")
            self.branch = self.plot(lambda x: x-2, [-2.8, 2], PURPLE)
            self.reveal(VGroup(self.plot(lambda x: x-2, [2, 5.8])))
            self.show(self.branch)
        if step == "negative":
            self.negative_marker = self.point(0, -2, "(0,-2)", RIGHT, PURPLE)
            self.reveal(self.negative_marker)
        if step == "mirror":
            self.mirror_arrow = Arrow(self.ax.c2p(0, -2), self.ax.c2p(0, 2),
                                      buff=0.1, color=GOLD, stroke_width=5)
            self.play(Create(self.mirror_arrow), run_time=0.8)
            self.show(self.mirror_arrow)
            self.reveal(self.point(0, 2, "(0,2)", RIGHT))
        if step == "positive":
            self.reveal(self.point(4, 2, "(4,2)", UP, CYAN))
        if step == "zero":
            self.reveal(self.point(2, 0, "(2,0)"))
        if step == "fold":
            self.art.remove(self.negative_marker, self.mirror_arrow)
            self.title_math("y=|x-2|")
            self.animate_replacement(self.branch, self.plot(lambda x: 2-x, [-2.8, 2], PURPLE), 1.65)
        if step == "compare":
            self.clear()
            self.title_math(r"|x-2|\quad\text{y}\quad |x|-2")
            self.reveal(VGroup(
                shared.formula(r"|x-2|", size=66).move_to([-1.85, 2.30, 0]),
                shared.formula(r"|x|-2", size=66, color=CYAN).move_to([1.45, 2.30, 0]),
                shared.formula("x=0", size=48).move_to([X, 3.50, 0]),
            ))
        if step == "compare_answer":
            self.reveal(VGroup(
                shared.formula(r"|{-2}|=2", size=45).move_to([-1.85, 0.9, 0]),
                shared.formula(r"0-2=-2", size=45, color=CYAN).move_to([1.45, 0.9, 0]),
            ))
        if step in ("above", "below", "mixed"):
            self.clear()
            self.grid([-3.15, 3.15, 1], [-5, 5, 1], [-2, 2], [-4, -2, 2, 4])
            if step == "above":
                self.title_math(r"y=|x^2+1|")
                self.reveal(VGroup(self.plot(lambda x: x*x+1, [-1.96, 1.96]),
                                   self.point(0, 1, "(0,1)", RIGHT)))
            if step == "below":
                self.title_math(r"g(x)=-x^2-1")
                self.branch = self.plot(lambda x: -x*x-1, [-1.96, 1.96], PURPLE)
                self.low = self.point(0, -1, "(0,-1)", RIGHT, PURPLE)
                self.reveal(self.low)
                self.show(self.branch)
            if step == "mixed":
                self.title_math(r"g(x)=x^2-4")
                self.branch = self.plot(lambda x: x*x-4, [-2, 2], PURPLE)
                self.reveal(VGroup(self.plot(lambda x: x*x-4, [-2.97, -2]),
                                   self.plot(lambda x: x*x-4, [2, 2.97]),
                                   self.point(-2, 0), self.point(2, 0)))
                self.show(self.branch)
        if step in ("below_fold", "mixed_fold"):
            self.art.remove(self.low)
            if step == "below_fold":
                self.title_math(r"y=|-x^2-1|")
                result = self.plot(lambda x: x*x+1, [-1.96, 1.96], PURPLE)
                marker = self.point(0, 1, "(0,1)", RIGHT)
            else:
                self.title_math(r"y=|x^2-4|")
                result = self.plot(lambda x: 4-x*x, [-2, 2], PURPLE)
                marker = self.point(0, 4, "(0,4)", RIGHT)
            self.animate_replacement(self.branch, result, 1.55)
            self.reveal(marker)
        if step == "mixed_center":
            self.low = self.point(0, -4, "(0,-4)", RIGHT, PURPLE)
            self.reveal(self.low)
        if step == "quiz":
            self.horizontal(3, -3.1, 3.1)
        if step == "hits":
            roots = (-7**0.5, -1, 1, 7**0.5)
            self.reveal(VGroup(*[self.point(x, 3) for x in roots]))
            self.reveal(VGroup(*[DashedLine(self.ax.c2p(x, 3), self.ax.c2p(x, 0), color=GOLD)
                                 for x in roots]))
        if step == "answer":
            self.reveal(VGroup(*[self.point(x, 0, tag, DOWN) for x, tag in
                                 zip((-7**0.5, -1, 1, 7**0.5), (r"-\sqrt7", "-1", "1", r"\sqrt7"))]))

    def atom(self, counts, symbol, x):
        atom = self.shell(counts, symbol, x).scale(1.17)
        distribution = shared.formula(r"\;,\;".join(str(n) for n in counts), size=36)
        distribution.move_to([x, -0.34, 0])
        return VGroup(atom, distribution)

    def atoms(self, step):
        if step == "neutrals":
            self.title_math(r"\mathrm{Na}\quad\mathrm{K}\quad\mathrm{Ne}")
            options = VGroup(*[shared.formula(s, size=69, color=col) for s, col in
                               [(r"\mathrm{Na}", GOLD), (r"\mathrm{K}", CYAN), (r"\mathrm{Ne}", PURPLE)]])
            options.arrange(RIGHT, buff=0.68).move_to([X, 1.55, 0])
            self.reveal(options)
        if step == "sodium":
            self.clear()
            self.title_math(r"\mathrm{Na}\quad Z=11")
            self.atom_na = self.atom([2, 8, 1], "Na", -1.75)
            self.reveal(self.atom_na)
        if step == "potassium":
            self.title_math(r"\mathrm{Na}\qquad\mathrm{K}")
            self.atom_k = self.atom([2, 8, 8, 1], "K", 1.40)
            self.reveal(self.atom_k)
        if step == "compare":
            line = DashedLine(self.atom_na[0][-2].get_center(), self.atom_k[0][-2].get_center(),
                              color=GOLD, stroke_width=3)
            self.play(Create(line), run_time=0.62)
            self.show(line)
        if step == "charge":
            self.clear()
            self.title_math(r"\mathrm{Na}\longrightarrow\mathrm{Na}^{+}+e^{-}")
            self.atom_na = self.atom([2, 8, 1], "Na", -1.75)
            self.show(self.atom_na)
        if step == "lose":
            electron = self.atom_na[0][-2].copy()
            self.add(electron)
            self.play(electron.animate.shift(UP * 0.44 + RIGHT * 1.10), run_time=0.85)
            self.remove(electron)
            self.animate_replacement(self.atom_na, self.atom([2, 8], "Na⁺", -1.75), 0.55)
            counter = shared.formula(r"11p^+,\;10e^-", size=39, color=CYAN).move_to([1.35, 1.45, 0])
            self.reveal(counter)
        if step in ("neon", "quiz", "answer"):
            self.clear()
            if step == "neon":
                self.title_math(r"\mathrm{Na}^{+}\qquad\mathrm{Ne}")
                self.reveal(VGroup(self.atom([2, 8], "Na⁺", -1.75), self.atom([2, 8], "Ne", 1.4)))
            elif step == "quiz":
                self.title_math(r"\mathrm{K}\longrightarrow\mathrm{K}^{+}")
                self.reveal(self.atom([2, 8, 8, 1], "K", X))
            else:
                self.title_math(r"\mathrm{K}^{+}\qquad\mathrm{Ar}")
                self.reveal(VGroup(self.atom([2, 8, 8], "K⁺", -1.75), self.atom([2, 8, 8], "Ar", 1.4)))

    def geometric_sum(self, step):
        if step == "whole":
            self.title_math(r"\frac12+\frac14+\frac18+\cdots")
            self.reveal(Rectangle(width=6.25, height=3.4, color=WHITE, stroke_width=3)
                        .move_to([X, 1.55, 0]))
        if step in ("half", "quarter", "eighth"):
            if step == "eighth":
                self.art.remove(self.quarter_marker)
            power = {"half": 1, "quarter": 2, "eighth": 3}[step]
            self.reveal(self.fill_fraction(power))
        if step == "quarter_total":
            marker = Line([X+1.56, 3.49, 0], [X+3.12, 3.49, 0], color=GOLD, stroke_width=4)
            self.quarter_marker = VGroup(
                marker, shared.formula(r"\frac14", size=30).next_to(marker, UP, buff=0.1),
            )
            self.reveal(self.quarter_marker)
        if step == "rest":
            for power in range(4, 9):
                piece = self.fill_fraction(power)
                self.play(FadeIn(piece), run_time=0.24)
                self.show(piece)
        if step == "limit":
            self.title_math(r"\frac12+\frac14+\frac18+\cdots=1")
        if step == "quiz":
            self.clear()
            self.title_math(r"\frac13+\frac19+\frac1{27}+\cdots")
            self.rows = VGroup()
            for prefix, y in [("S=", 2.35), ("3S=1+", 1.02)]:
                tail = shared.formula(r"\frac13+\frac19+\frac1{27}+\cdots",
                                      size=41, max_width=3.95).move_to([0.83, y, 0])
                lhs = shared.formula(prefix, size=44, color=CYAN).next_to(tail, LEFT, buff=0.13)
                self.rows.add(VGroup(lhs, tail))
            self.reveal(self.rows[0])
        if step == "shift":
            self.reveal(self.rows[1])
        if step == "cancel":
            cancellations = VGroup(*[
                Line(row[1].get_left() + DOWN * 0.1, row[1].get_right() + UP * 0.1,
                     color="#FF9A8F", stroke_width=4)
                for row in self.rows
            ])
            self.play(Create(cancellations), run_time=0.9)
            self.show(cancellations)
            self.reveal(shared.formula("2S=1", size=50).move_to([X, 0.05, 0]))
        if step == "answer":
            self.clear()
            self.reveal(shared.formula(r"S=\frac12", size=98).move_to([X, 1.65, 0]))


def decode_voice(path):
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "48000",
        "-f", "f32le", "-",
    ])
    return np.frombuffer(data, dtype="<f4")


def voice_master(cues, video_duration, work):
    rate = 48000
    master = np.zeros(round(video_duration * rate), dtype=np.float32)
    windows = []
    previous_end = 0
    for start, path, words in cues:
        samples = decode_voice(path)
        offset = round(start * rate)
        if offset < previous_end or offset + len(samples) > len(master):
            raise ValueError(f"Overlapping or truncated narration at {start:.3f}s: {path.name}")
        peak = float(np.max(np.abs(samples)))
        if peak < 0.06:
            raise ValueError(f"Narration has no audible signal: {path.name}")
        samples = samples * min(3.0, 0.77 / peak)
        master[offset:offset + len(samples)] = samples
        previous_end = offset + len(samples)
        for first, last, _ in shared.caption_cues(words, start):
            begin, end = round(first * rate), round(last * rate)
            excerpt = master[begin:end]
            if len(excerpt) and np.sqrt(np.mean(excerpt ** 2)) >= 0.015:
                windows.append((begin, end))
    with wave.open(str(work / "voice.wav"), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        output.writeframes((master * 32767).astype("<i2").tobytes())
    return master, windows


def publish(name, clips, work, *, scene_class=Classroom, destination=ROOT):
    with tempconfig({
        "pixel_width": 1080, "pixel_height": 1920, "frame_rate": 24,
        "frame_width": 9, "frame_height": 16, "media_dir": str(work),
        "video_dir": str(work), "output_file": name,
        "progress_bar": "none", "verbosity": "WARNING",
    }):
        scene = scene_class(name, clips)
        scene.render()
    source = work / f"{name}.mp4"
    length = float(shared.probe(source)["format"]["duration"])
    master, windows = voice_master(scene.voice_cues, length, work)
    shared.write_captions(scene.cues, work, name)
    pending = destination / f"{name}.pending.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(source), "-i", "voice.wav",
        "-map", "0:v:0", "-map", "1:a:0", "-vf", "ass=captions.ass",
        "-c:v", "libx264", "-preset", "veryfast", "-threads", "3", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(pending),
    ], cwd=work, check=True)
    rendered = decode_voice(pending)
    for begin, end in windows:
        expected, actual = master[begin:end], rendered[begin:end]
        if len(actual) != len(expected) or np.linalg.norm(actual-expected) > 0.28 * np.linalg.norm(expected):
            raise ValueError(f"Audio differs from the voice master at {begin / 48000:.2f}s")
    if len(windows) < len(scene.cues) * 0.9:
        raise ValueError(f"Too few subtitle windows with detectable speech: {len(windows)}")
    streams = {stream["codec_type"]: stream for stream in shared.probe(pending)["streams"]}
    if (streams["video"]["width"], streams["video"]["height"]) != (1080, 1920):
        raise ValueError("Unexpected output dimensions")
    (work / "audio-audit.json").write_text(json.dumps({
        "duration": length, "narration_segments": len(scene.voice_cues),
        "checked_subtitle_windows": len(windows), "subtitle_windows": len(scene.cues),
    }), encoding="utf-8")
    pending.replace(destination / f"{name}.mp4")
    (destination / f"{name}.srt").write_bytes((work / f"{name}.srt").read_bytes())
    print(f"{name}: {length:.2f}s, {len(windows)} speech windows verified", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", choices=EPISODES)
    args = parser.parse_args()
    shared.EPISODES = {key: [(spoken, title, detail) for _, spoken, title, detail in beats]
                       for key, beats in EPISODES.items()}
    shared.STILLS = shared.ROOT / "output" / "zenit-edicion-cinematica" / "_produccion" / "escenas"
    work = ROOT / "_produccion" / args.episode
    work.mkdir(parents=True, exist_ok=True)
    clips = asyncio.run(shared.narration(args.episode, work, rate="+0%"))
    publish(args.episode, clips, work)


if __name__ == "__main__":
    main()
