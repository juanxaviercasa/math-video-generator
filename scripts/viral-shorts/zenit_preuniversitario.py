"""Four worked lessons for Sistema Zénit's pre-university audience."""

import argparse
import asyncio

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, DashedLine, Dot, FadeIn, FadeOut, Flash,
    Indicate, Line, Rectangle, VGroup, ValueTracker, always_redraw,
    config,
)

import zenit_pilots as shared


LESSONS = {
    "01-parabola": [
        ("¿Cuántas raíces tiene esta cuadrática? Tienes dos segundos.", "¿CUÁNTAS RAÍCES?", "MIRA ANTES DE CALCULAR"),
        ("En un simulacro, esa pregunta puede ser un regalo. Voy a cambiar un solo número y vas a ver los tres casos.", "Una curva, tres casos", r"$y=(x-3)^2+k"),
        ("Ubica primero el vértice. El tres mueve la curva a la derecha. La letra ka le cambia la altura.", "Lee el vértice", r"$V=(3,k)"),
        ("Pon ka igual a dos. El punto más bajo queda arriba del eje. ¿Puede la altura valer cero? Imposible.", "Ninguna raíz real", r"$k=2"),
        ("Ahora bajo la curva hasta que apenas toque. ¿Dónde quedó el único punto que cumple la ecuación?", "El contacto", r"$k=0"),
        ("En equis igual a tres. En el examen, eso se llama raíz doble. En la gráfica ves un solo punto.", "Una raíz real distinta", r"$x=3"),
        ("Ahora sí: bajo cuatro unidades más. Antes de despejar, señala dónde esperarías ver las dos raíces.", "Predice los dos cortes", r"$k=-4"),
        ("Para llegar al eje hay que subir cuatro desde el vértice. El cuadrado vale cuatro cuando estás a dos pasos del tres.", "Dos pasos del centro", r"$(x-3)^2=4"),
        ("Uno y cinco. Si leíste solo el cinco, te faltó caminar los dos pasos hacia la izquierda.", "Dos raíces reales", r"$x=1\qquad x=5"),
        ("Te toca. Si ka vale menos nueve, ¿cuántos pasos te separan del tres? Piénsalo antes de que aparezcan los cortes.", "Reto de admisión", r"$y=(x-3)^2-9"),
        ("Tres pasos. Cero y seis. Si la cuadrática viene en forma de vértice, ya sabes qué mirar.", "Tres pasos a cada lado", r"$x=0\qquad x=6"),
        ("Prueba a mover el vértice en el laboratorio de funciones.", "Mueve el vértice", "sistemazenit.com/empieza"),
    ],
    "02-valor-absoluto": [
        ("¿Esta gráfica es una uve o una doble uve?", "¿UVE O DOBLE UVE?", "EL VALOR ABSOLUTO TIENE TRAMPA"),
        ("En admisión te pueden pedir la gráfica entera, no solo las soluciones. Para dibujarla rápido, empieza por lo que está dentro de las barras.", "Empieza por dentro", r"$g(x)=x-2"),
        ("Aquí tienes la recta equis menos dos. Corta el eje en dos. A la izquierda, sus alturas son negativas.", "Dibuja la recta interior", r"$y=x-2"),
        ("Ahora imagina que el eje equis es un espejo. Lo de arriba se queda. Lo de abajo se voltea hacia arriba.", "Usa el eje X como espejo", r"$y=|g(x)|"),
        ("Mira el punto que estaba a dos unidades por debajo. Ahora queda a dos por encima. Su equis sigue siendo cero.", "Misma x, altura opuesta", r"$(0,-2)\to (0,2)"),
        ("Ya tienes la uve de vértice en dos. Si te piden dónde la altura es tres, dibuja una horizontal a esa altura.", "La uve ya está lista", r"$|x-2|=3"),
        ("Léelo como distancia. Desde dos, tres pasos a la izquierda dan menos uno. Tres a la derecha dan cinco.", "Lee los dos cruces", r"$x=-1\qquad x=5"),
        ("Ahora viene la trampa del simulacro. Si dentro hay una parábola, ¿el valor absoluto también dibuja una uve?", "Cambia la función interior", r"$g(x)=x^2-4"),
        ("Primero dibuja la parábola. Sus ceros están en menos dos y dos. Entre ellos, la curva queda debajo del eje.", "Marca los ceros", r"$x=-2\qquad x=2"),
        ("Voltea solo ese tramo. Las ramas exteriores se quedan quietas. Ahora sí: sale una doble uve.", "Refleja solo el tramo negativo", r"$y=|x^2-4|"),
        ("Reto rápido. ¿Qué altura tiene el centro? Era menos cuatro. Ahora vale cuatro. Los dos ceros se quedan en su sitio.", "Comprueba el centro", r"$|0^2-4|=4"),
        ("Guarda el método para tu simulacro: dibuja, marca los ceros y refleja lo negativo.", "Dibuja · Marca · Refleja", "Guárdalo para tu simulacro"),
    ],
    "03-sodio-potasio": [
        ("En admisión: ¿el sodio se parece más al potasio o al neón?", "¿POTASIO O NEÓN?", "UNA PREGUNTA DE ADMISIÓN"),
        ("Te pueden tentar con el neón. Está a un solo electrón del sodio. Pero fíjate en cuál de los tres tiene el mismo patrón por fuera.", "Compara la última capa", "La pista está en los electrones"),
        ("Sodio neutro: once electrones. Dos en la primera capa, ocho en la segunda y uno en la tercera.", "Sodio neutro", r"$2\;\cdot\;8\;\cdot\;1"),
        ("Ese último electrón es el que resaltamos. En esta pregunta importa más su posición que el total de electrones.", "Un electrón de valencia", "Mira el punto dorado"),
        ("El potasio tiene diecinueve electrones. Adivina cuántos quedan en su capa más externa.", "Potasio neutro", r"$Z=19"),
        ("Uno también. Está en la cuarta capa. Los dos son metales del grupo uno y tienden a formar iones positivos.", "Mismo electrón exterior", r"$2\;\cdot\;8\;\cdot\;8\;\cdot\;1"),
        ("Ahora cuidado con el enunciado. Si te preguntan por el ion sodio, ya perdiste ese electrón. ¿Cuántos quedan?", "Cambia de átomo a ion", r"$\mathrm{Na}\rightarrow\mathrm{Na}^{+}+e^-"),
        ("Diez. El ion sodio sí tiene el mismo número de electrones que el neón. Por eso decimos que son isoelectrónicos.", "Ion sodio y neón", r"$\mathrm{Na}^{+}:10\qquad\mathrm{Ne}:10"),
        ("¿Ves la diferencia? El sodio neutro se parece químicamente al potasio. El ion sodio comparte el número de electrones con el neón.", "Lee qué te están pidiendo", "Propiedades o número de electrones"),
        ("Ahora te toca. El potasio tenía diecinueve. Si forma ka más, ¿cuántos electrones tiene y con qué gas noble coincide?", "Reto de admisión", r"$\mathrm{K}^{+}:\quad 19-1"),
        ("Dieciocho: argón. En este tipo de pregunta, cuenta después de aplicar la carga.", "Potasio y argón", r"$\mathrm{K}^{+}:18\qquad\mathrm{Ar}:18"),
        ("Comprueba los tres elementos en la tabla interactiva de mi bio.", "Comprueba en la tabla", "Tabla interactiva en la bio"),
    ],
    "04-infinitas-mitades": [
        ("Si siempre queda un hueco, ¿cómo puede la suma dar uno?", "SIEMPRE QUEDA UN HUECO", "¿CÓMO SUMA EXACTAMENTE UNO?"),
        ("Esto sale en admisión como suma geométrica. Te muestro el dibujo y luego lo aplicamos a una serie que empieza en un tercio.", "De la figura al examen", "Una regla para dos series"),
        ("El área total vale uno. Colorea la mitad. Te queda media figura en blanco.", "Primer corte", r"$\frac12"),
        ("Ahora toma solo el hueco. Su mitad es un cuarto del total. Ya llevas tres cuartos.", "Segundo corte", r"$\frac12+\frac14=\frac34"),
        ("¿Qué fracción queda libre después del tercer corte? Si ves un cuarto vacío, vuelve a partir ese cuarto en dos.", "Predice el hueco", "Parte en dos lo que queda"),
        ("Queda un octavo. Después un dieciseisavo. Cada paso deja un resto, pero el resto se va haciendo tan pequeño como quieras.", "El resto se encoge", r"$\frac18\quad\frac1{16}\quad\frac1{32}\quad\cdots"),
        ("Ahí está el truco: en un corte nunca llegas a uno. Al tomar el límite, el hueco tiende a cero. El área pintada tiende a uno.", "El límite llena el rectángulo", r"$\frac12+\frac14+\frac18+\cdots=1"),
        ("Cambiemos el examen. Un tercio, un noveno, un veintisieteavo. Si marcas uno por costumbre, caes en la trampa.", "Reto de admisión", r"$S=\frac13+\frac19+\frac1{27}+\cdots"),
        ("Multiplica toda la suma por tres. Aparece un uno adelante. Todo lo demás vuelve a ser la misma suma ese.", "Desplaza los términos", r"$3S=1+\frac13+\frac19+\cdots"),
        ("Ahora réstale ese a ambos lados. La cola desaparece. ¿Cuánto vale ese si dos eses suman uno?", "Cancela la cola", r"$3S-S=1"),
        ("Un medio. La regla general es primer término entre uno menos la razón, siempre que la razón tenga valor absoluto menor que uno.", "Resultado y regla", r"$S=\frac12\quad\quad S=\frac{a_1}{1-r},\ |r|<1"),
        ("Guarda el dibujo y la resta para el próximo simulacro.", "Guarda la demostración", "Series geométricas"),
    ],
}

TITLES = {
    "01-parabola": ("RAÍCES SIN DESARROLLAR", r"y=(x-3)^2+k"),
    "02-valor-absoluto": ("GRAFICA EL VALOR ABSOLUTO", r"y=|x-2|"),
    "03-sodio-potasio": ("¿ÁTOMO O ION?", r"\mathrm{Na}\qquad\mathrm{K}\qquad\mathrm{Ne}"),
    "04-infinitas-mitades": ("SUMA GEOMÉTRICA", r"\frac12+\frac14+\frac18+\cdots"),
}


class Lesson(shared.Pilot):
    def card(self, heading, detail):
        if detail.startswith("$"):
            item = shared.formula(detail[1:], size=47)
        else:
            item = shared.label(detail, 28, shared.MUTED)
        return VGroup(
            shared.panel(-3.45, 3.4),
            shared.label(heading, 32).move_to([shared.X, -2.46, 0]),
            item.move_to([shared.X, -3.23, 0]),
            Line([shared.X - 3.16, -3.88, 0], [shared.X + 3.16, -3.88, 0],
                 color="#46617A", stroke_width=1.4),
        )

    def construct(self):
        title, equation = TITLES[self.name]
        self.background = Rectangle(
            width=9, height=16, fill_opacity=1, stroke_width=0,
            fill_color={
                "01-parabola": "#081928", "02-valor-absoluto": "#171427",
                "03-sodio-potasio": "#0A201F", "04-infinitas-mitades": "#1F1A16",
            }[self.name],
        )
        badge = shared.label(title, 25, shared.CYAN).move_to([shared.X, 6.8, 0])
        self.equation = shared.formula(equation).move_to([shared.X, 5.62, 0])
        self.add(self.background, badge, shared.panel(5.62, 1.44), self.equation)
        shot = self.photo_shot(*LESSONS[self.name][0][1:])
        self.add(shot)
        visual = {
            "01-parabola": self.roots_lesson,
            "02-valor-absoluto": self.reflection_lesson,
            "03-sodio-potasio": self.chem_lesson,
            "04-infinitas-mitades": self.sum_lesson,
        }[self.name]
        card = None
        for index, ((_, title, detail), (audio, duration, words)) in enumerate(
            zip(LESSONS[self.name], self.clips, strict=True)
        ):
            start = self.time
            self.add_sound(str(audio), time_offset=0.055)
            self.cues.extend(shared.caption_cues(words, start + 0.055))
            if index == 1:
                self.play(FadeOut(shot, shift=LEFT * 0.28), run_time=0.38)
            if 0 < index < 11:
                if card is not None:
                    self.remove(card)
                card = self.card(title, detail)
                self.add(card)
                visual(index)
            if index == 11:
                self.outro()
            if index in (0, 1, 3, 5, 7, 9, 10, 11):
                self.hits.append((index, start))
            self.wait(max(1 / config.frame_rate, duration + 0.12 - (self.time - start)))

    def change_equation(self, tex):
        next_equation = shared.formula(tex).move_to(self.equation)
        self.play(FadeOut(self.equation, shift=UP * 0.12),
                  FadeIn(next_equation, shift=UP * 0.12), run_time=0.34)
        self.equation = next_equation

    def roots_lesson(self, index):
        if index == 1:
            self.graph = ax = self.axes([-1, 7, 1], [-10, 6, 2])
            self.height = k = ValueTracker(2)
            axis_line = Line(ax.c2p(-1, 0), ax.c2p(7, 0), color=shared.GOLD, stroke_width=3)
            curve = always_redraw(lambda: ax.plot(
                lambda x: (x - 3) ** 2 + k.get_value(),
                x_range=[3 - min(4, np.sqrt(5.6-k.get_value())),
                         3 + min(4, np.sqrt(5.6-k.get_value()))],
                color=shared.CYAN, stroke_width=6,
            ))
            dot = always_redraw(lambda: Dot(ax.c2p(3, k.get_value()), color=shared.GOLD, radius=0.10))
            self.add(ax, axis_line, curve, dot)
        if index == 2:
            self.play(Create(DashedLine(self.graph.c2p(3, -9.5), self.graph.c2p(3, 5.5),
                                        color="#8A9FC3")), run_time=0.65)
        if index == 3:
            self.change_equation(r"y=(x-3)^2+2")
            self.play(Flash(self.graph.c2p(3, 2), color=shared.GOLD), run_time=0.55)
        if index in (4, 6, 10):
            height = {4: 0, 6: -4, 10: -9}[index]
            self.play(self.height.animate.set_value(height), run_time=1.35)
            tex = {4: "y=(x-3)^2", 6: "y=(x-3)^2-4", 10: "y=(x-3)^2-9"}[index]
            self.change_equation(tex)
        if index == 5:
            self.play(Flash(self.graph.c2p(3, 0), color=shared.GOLD), run_time=0.62)
        if index == 7:
            ax = self.graph
            self.distance = VGroup(*[
                Arrow(ax.c2p(3, -0.5), ax.c2p(x, -0.5), buff=0, color=shared.GOLD)
                for x in (1, 5)
            ])
            self.play(Create(self.distance), run_time=0.72)
        if index in (8, 10):
            points = (1, 5) if index == 8 else (0, 6)
            self.root_marks = VGroup(*[
                VGroup(Dot(self.graph.c2p(x, 0), color=shared.GOLD),
                       shared.label(str(x), 23).next_to(self.graph.c2p(x, 0), UP, buff=0.15))
                for x in points
            ])
            self.play(FadeIn(self.root_marks), run_time=0.46)
        if index == 9:
            self.play(FadeOut(self.root_marks), FadeOut(self.distance), run_time=0.33)

    def reflection_lesson(self, index):
        if index == 1:
            self.graph = ax = self.axes([-3, 6, 1], [-5, 5, 1])
            self.mirror_axis = Line(ax.c2p(-3, 0), ax.c2p(6, 0), color=shared.GOLD, stroke_width=3)
            self.add(ax, self.mirror_axis)
        if index == 2:
            ax = self.graph
            self.fixed = ax.plot(lambda x: x - 2, x_range=[2, 6],
                                 color=shared.CYAN, stroke_width=6)
            self.fold = flip = ValueTracker(1)
            self.lower = always_redraw(lambda: ax.plot(
                lambda x: flip.get_value() * (x - 2), x_range=[-3, 2],
                color="#CAAAFF", stroke_width=6,
            ))
            self.center = Dot(ax.c2p(2, 0), color=shared.GOLD, radius=0.09)
            self.play(Create(self.fixed), FadeIn(self.lower), FadeIn(self.center), run_time=0.68)
        if index == 3:
            self.play(self.fold.animate.set_value(-1), run_time=1.6)
        if index == 4:
            ax = self.graph
            self.mirror_mark = VGroup(
                DashedLine(ax.c2p(0, -2), ax.c2p(0, 2), color=shared.GOLD),
                Dot(ax.c2p(0, -2), color="#CAAAFF"),
                Dot(ax.c2p(0, 2), color=shared.GOLD),
            )
            self.play(Create(self.mirror_mark), run_time=0.7)
        if index == 5:
            ax = self.graph
            self.level = Line(ax.c2p(-3, 3), ax.c2p(6, 3), color=shared.GOLD, stroke_width=4)
            self.play(FadeOut(self.mirror_mark), Create(self.level), run_time=0.60)
        if index == 6:
            self.solutions = VGroup(*[
                VGroup(Dot(self.graph.c2p(x, 3), color=shared.GOLD, radius=0.1),
                       shared.label(str(x), 23).next_to(self.graph.c2p(x, 3), UP, buff=0.14))
                for x in (-1, 5)
            ])
            self.play(FadeIn(self.solutions), run_time=0.45)
        if index == 7:
            self.play(*[FadeOut(part) for part in
                        (self.graph, self.mirror_axis, self.fixed, self.lower, self.center,
                         self.level, self.solutions)],
                      run_time=0.40)
            self.change_equation(r"y=|x^2-4|")
            self.graph = ax = self.axes([-3, 3, 1], [-5, 5, 1])
            self.add(ax, Line(ax.c2p(-3, 0), ax.c2p(3, 0), color=shared.GOLD, stroke_width=3))
        if index == 8:
            ax = self.graph
            self.fold = flip = ValueTracker(1)
            middle = always_redraw(lambda: ax.plot(
                lambda x: flip.get_value() * (x * x - 4),
                x_range=[-2, 2], color="#CAAAFF", stroke_width=6,
            ))
            outside = VGroup(*[
                ax.plot(lambda x: x * x - 4, x_range=bounds,
                        color=shared.CYAN, stroke_width=6)
                for bounds in [(-2.94, -2), (2, 2.94)]
            ])
            marks = VGroup(*[
                VGroup(Dot(ax.c2p(x, 0), color=shared.GOLD),
                       shared.label(str(x), 23).next_to(ax.c2p(x, 0), DOWN, buff=0.18))
                for x in (-2, 2)
            ])
            self.play(Create(outside), FadeIn(middle), FadeIn(marks), run_time=0.85)
        if index == 9:
            self.play(self.fold.animate.set_value(-1), run_time=1.65)
        if index == 10:
            target = self.graph.c2p(0, 4)
            self.add(Dot(target, color=shared.GOLD, radius=0.1))
            self.play(Flash(target, color=shared.GOLD, flash_radius=0.32), run_time=0.57)

    def chem_lesson(self, index):
        if index == 1:
            self.chemistry(0)
        if index == 2:
            self.chemistry(2)
        if index == 3:
            self.play(Flash(self.sodium[-2].get_center(), color=shared.GOLD), run_time=0.62)
        if index == 4:
            self.chemistry(4)
        if index == 5:
            self.play(Flash(self.potassium[-2].get_center(), color=shared.GOLD), run_time=0.62)
        if index == 6:
            electrons = VGroup(self.sodium[-2].copy(), self.potassium[-2].copy())
            self.sodium_ion = self.shell([2, 8], "Na⁺", -1.8)
            self.potassium_ion = self.shell([2, 8, 8], "K⁺", 1.4)
            self.add(electrons)
            self.play(
                FadeOut(self.sodium), FadeOut(self.potassium),
                FadeIn(self.sodium_ion), FadeIn(self.potassium_ion),
                electrons[0].animate.shift(UP * 0.70 + LEFT * 0.4),
                electrons[1].animate.shift(UP * 0.70 + RIGHT * 0.4),
                run_time=0.75,
            )
            self.play(FadeOut(electrons), run_time=0.26)
            self.change_equation(r"\mathrm{Na}^{+}\qquad\mathrm{K}^{+}")
        if index == 7:
            self.neon = self.shell([2, 8], "Ne", 1.4)
            self.play(FadeOut(self.potassium_ion), FadeIn(self.neon, shift=RIGHT * 0.12),
                      run_time=0.62)
            self.change_equation(r"\mathrm{Na}^{+}\qquad\mathrm{Ne}")
        if index == 8:
            self.play(Indicate(self.neon, color=shared.GOLD, scale_factor=1.06), run_time=0.55)
        if index == 9:
            self.change_equation(r"\mathrm{K}^{+}\qquad\mathrm{Ar}")
            self.play(FadeOut(self.sodium_ion), FadeOut(self.neon), run_time=0.37)
            self.ion_pair = VGroup(self.shell([2, 8, 8], "K⁺", -1.8),
                                   self.shell([2, 8, 8], "Ar", 1.4))
            self.play(FadeIn(self.ion_pair), run_time=0.55)
        if index == 10:
            self.play(Indicate(self.ion_pair, color=shared.GOLD, scale_factor=1.06), run_time=0.60)

    def sum_lesson(self, index):
        if index == 1:
            self.mosaic = VGroup(Rectangle(width=6.25, height=3.4, color=shared.MUTED)
                                 .move_to([shared.X, 1.55, 0]))
            self.play(Create(self.mosaic), run_time=0.63)
        if index in (2, 3, 4):
            part = self.fill_fraction(index - 1)
            self.mosaic.add(part)
            self.play(FadeIn(part, shift=RIGHT * 0.22), run_time=0.62)
        if index == 5:
            for power in range(4, 9):
                part = self.fill_fraction(power)
                self.mosaic.add(part)
                self.play(FadeIn(part), run_time=0.22)
        if index == 6:
            self.play(Indicate(self.mosaic, color=shared.CYAN, scale_factor=1.035), run_time=0.7)
        if index == 7:
            self.play(FadeOut(self.mosaic, shift=LEFT * 0.28), run_time=0.38)
            self.change_equation(r"S=\frac13+\frac19+\frac1{27}+\cdots")
            self.rows = VGroup()
            for prefix, y in [("S=", 2.25), ("3S=1+", 1.0)]:
                tail = shared.formula(r"\frac13+\frac19+\frac1{27}+\cdots",
                                      size=40, max_width=3.7).move_to([0.88, y, 0])
                lhs = shared.formula(prefix, size=42, color=shared.CYAN)
                lhs.next_to(tail, LEFT, buff=0.12)
                self.rows.add(VGroup(lhs, tail))
            self.play(FadeIn(self.rows[0], shift=UP * 0.19), run_time=0.50)
        if index == 8:
            self.play(FadeIn(self.rows[1], shift=RIGHT * 0.24), run_time=0.56)
        if index == 9:
            cancellations = VGroup(*[
                Line(row[1].get_left() + DOWN * 0.12, row[1].get_right() + UP * 0.12,
                     color="#FF857D", stroke_width=4)
                for row in self.rows
            ])
            self.play(Create(cancellations), run_time=0.52)
            self.play(FadeOut(cancellations), FadeOut(self.rows[0]), FadeOut(self.rows[1]),
                      run_time=0.45)
            self.result = shared.formula(r"2S=1", size=78).move_to([shared.X, 1.58, 0])
            self.play(FadeIn(self.result, shift=UP * 0.22), run_time=0.50)
        if index == 10:
            answer = shared.formula(r"S=\frac12", size=88).move_to(self.result)
            self.play(FadeOut(self.result), FadeIn(answer, shift=UP * 0.22), run_time=0.55)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", choices=LESSONS)
    parser.add_argument("--narration-only", action="store_true")
    args = parser.parse_args()
    shared.STILLS = shared.ROOT / "output" / "zenit-edicion-cinematica" / "_produccion" / "escenas"
    shared.OUTPUT = shared.ROOT / "output" / "zenit-preuniversitario"
    shared.EPISODES = LESSONS
    if args.narration_only:
        work = shared.OUTPUT / "_produccion" / args.episode
        work.mkdir(parents=True, exist_ok=True)
        asyncio.run(shared.narration(args.episode, work, rate="+8%"))
    else:
        shared.render(args.episode, scene_class=Lesson, rate="+8%")


if __name__ == "__main__":
    main()
