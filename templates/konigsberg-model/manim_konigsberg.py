"""Full-screen 9:16 Zénit Manim scene synced pixel-for-pixel to illustrated Königsberg & one-stroke examples."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parents[2]
sys.path.insert(0, str(ROOT_DIR / "scripts" / "viral-shorts"))

import numpy as np  # noqa: E402
from manim import *  # noqa: E402
from zenit_manim_base import (  # noqa: E402
    CYAN,
    EMERALD,
    GOLD,
    RED,
    WHITE,
    X,
    ZenitFullScene,
    make_card_ded,
    make_formula,
    make_label,
    utt_time,
)

TIMELINE_PATH = PROJECT_DIR / "audio" / "narration_timeline.json"


def make_g_node(pos: np.ndarray, text: str, color: str = GOLD, radius: float = 0.36) -> VGroup:
    halo = Circle(radius=radius * 1.24, color=color, stroke_width=2.0, stroke_opacity=0.45)
    c = Circle(radius=radius, color=color, stroke_width=3.8, fill_color="#080D1B", fill_opacity=0.94)
    lbl = Text(text, font="Segoe UI", font_size=30, weight=BOLD, color=WHITE)
    return VGroup(halo, c, lbl).move_to(pos)


def make_zone_pill(pos: np.ndarray, text: str, color: str = GOLD) -> VGroup:
    lbl = Text(text, font="Segoe UI", font_size=18, weight=BOLD, color=WHITE)
    box = RoundedRectangle(
        width=max(1.25, lbl.width + 0.34),
        height=0.42,
        corner_radius=0.21,
        color=color,
        stroke_width=2.4,
        fill_color="#080D1B",
        fill_opacity=0.88,
    )
    lbl.move_to(box)
    return VGroup(box, lbl).move_to(pos)


def make_bridge_pin(pos: np.ndarray, num: int, color: str = GOLD) -> VGroup:
    c = Circle(radius=0.20, color=color, stroke_width=2.6, fill_color="#080D1B", fill_opacity=0.94)
    lbl = Text(str(num), font="Segoe UI", font_size=18, weight=BOLD, color=color)
    return VGroup(c, lbl).move_to(pos)


def make_deg_dot(pos: np.ndarray, deg: int, color: str = RED, radius: float = 0.25) -> VGroup:
    c = Circle(radius=radius, color=color, stroke_width=3.0, fill_color="#080D1B", fill_opacity=0.96)
    lbl = Text(str(deg), font="Segoe UI", font_size=22, weight=BOLD, color=WHITE)
    return VGroup(c, lbl).move_to(pos)


class KonigsbergFullScene(ZenitFullScene):
    def construct(self) -> None:
        self.setup_state()
        data = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
        segs = {s["id"]: s for s in data["segments"]}
        total_dur = float(data["total_duration"])

        # Exact pixel-matched coordinates on illus_01_konigsberg_map_shifted.jpg
        pa = np.array([-0.45, 3.72, 0.0])   # Orilla Norte
        pc = np.array([-0.09, 1.52, 0.0])   # Isla Centro
        pd = np.array([2.68, 1.44, 0.0])    # Isla Este
        pb = np.array([-0.45, -0.88, 0.0])  # Orilla Sur

        b_pos = [
            np.array([-1.67, 2.40, 0.0]),   # 0: B1 Norte <-> Centro (izq)
            np.array([-0.41, 2.88, 0.0]),   # 1: B2 Norte <-> Centro (der)
            np.array([-1.67, 0.32, 0.0]),   # 2: B3 Sur <-> Centro (izq)
            np.array([-0.23, 0.08, 0.0]),   # 3: B4 Sur <-> Centro (der)
            np.array([2.21, 3.76, 0.0]),    # 4: B5 Norte <-> Este
            np.array([1.98, 1.44, 0.0]),    # 5: B6 Centro <-> Este
            np.array([2.39, -0.48, 0.0]),   # 6: B7 Sur <-> Este
        ]

        map_edge_specs = [
            (pc, b_pos[0], pa, GOLD),
            (pa, b_pos[1], pc, GOLD),
            (pc, b_pos[2], pb, GOLD),
            (pb, b_pos[3], pc, GOLD),
            (pa, b_pos[4], pd, CYAN),
            (pc, b_pos[5], pd, EMERALD),
            (pb, b_pos[6], pd, CYAN),
        ]

        # --- BEAT 0: HOOK -> 7 REAL BRIDGES LIT DIRECTLY ON AERIAL MAP ---
        self.set_header("RETO DE LOS 7 PUENTES", "CRÚZALOS SIN REPETIR", eq_color=GOLD, is_math=False)
        self.swap_ded(
            make_card_ded(
                "4 ZONAS UNIDAS POR 7 PUENTES",
                "Cruza todos 1 sola vez sin repetir",
                is_math=False,
                detail_color=CYAN,
                border_color=GOLD,
            )
        )

        zone_pills = VGroup(
            make_zone_pill(pa, "NORTE", CYAN),
            make_zone_pill(pc, "CENTRO", GOLD),
            make_zone_pill(pd, "ESTE", EMERALD),
            make_zone_pill(pb, "SUR", CYAN),
        )
        pins = VGroup(*[make_bridge_pin(b_pos[i], i + 1, GOLD) for i in range(7)])
        self.art = VGroup(zone_pills, pins)
        self.play(FadeIn(zone_pills, scale=0.95), run_time=0.65)
        self.play(LaggedStart(*[FadeIn(p, scale=1.25) for p in pins], lag_ratio=0.12), run_time=1.35)
        self.wait_until(segs["super_hook"]["start"])

        # --- BEAT 1: SUPER HOOK -> LIVE WALK ATTEMPT TRAPPED ON #7 ---
        self.set_header("KÖNIGSBERG · 1736", "SIEMPRE QUEDABAS ATRAPADO", eq_color=RED, is_math=False)
        self.swap_ded(
            make_card_ded(
                "INTENTO EN VIVO",
                "Verde = cruzado · Rojo = bloqueado",
                is_math=False,
                detail_color=GOLD,
                border_color=RED,
            )
        )

        walker = VGroup(
            Circle(radius=0.28, color=EMERALD, fill_color=EMERALD, fill_opacity=0.28, stroke_width=2.5),
            Dot(radius=0.13, color=WHITE),
        ).move_to(pc)
        self.art.add(walker)
        self.play(FadeIn(walker, scale=1.2), run_time=0.30)

        # Cross bridges 1 -> 2 -> 3 -> 4 -> 6 -> 5 and get stuck at Norte while Bridge #7 (Sur<->Este) remains uncrossed!
        walk_seq = [
            (pc, b_pos[0], pa, 0),
            (pa, b_pos[1], pc, 1),
            (pc, b_pos[2], pb, 2),
            (pb, b_pos[3], pc, 3),
            (pc, b_pos[5], pd, 5),
            (pd, b_pos[4], pa, 4),
        ]
        trail_lines = VGroup()
        self.art.add(trail_lines)
        for p_start, p_mid, p_end, idx in walk_seq:
            seg_a = Line(p_start, p_mid, color=EMERALD, stroke_width=5.0)
            seg_b = Line(p_mid, p_end, color=EMERALD, stroke_width=5.0)
            trail_lines.add(seg_a, seg_b)
            self.play(
                MoveAlongPath(walker, seg_a),
                Create(seg_a),
                pins[idx][0].animate.set_color(EMERALD),
                pins[idx][1].animate.set_color(EMERALD),
                run_time=0.34,
            )
            self.play(MoveAlongPath(walker, seg_b), Create(seg_b), run_time=0.34)

        stuck_box = RoundedRectangle(
            width=4.1, height=0.66, corner_radius=0.14,
            color=RED, fill_color="#2A0912", fill_opacity=0.94, stroke_width=2.8,
        ).move_to([0.25, -0.30, 0])
        stuck_txt = make_label("✗ BLOQUEADO · FALTA EL #7", size=19, color=RED, max_width=3.8).move_to(stuck_box)
        self.art.add(stuck_box, stuck_txt)
        self.play(
            walker[0].animate.set_color(RED),
            pins[6][0].animate.set_color(RED),
            pins[6][1].animate.set_color(RED),
            FadeIn(stuck_box, scale=1.08),
            FadeIn(stuck_txt),
            run_time=0.55,
        )
        self.wait_until(utt_time(segs["super_hook"], 2, 0.60) - 1.35)
        self.clear_art()
        self.wait_until(segs["open_loop"]["start"])

        # --- BEAT 2: OPEN LOOP -> EULER IN SLIPPERS AT HOME (CLEAR FACE) ---
        self.set_header("EULER EN PANTUFLAS", r"5,040+\ \text{rutas}", eq_color=CYAN)
        self.swap_ded(
            make_card_ded(
                "SIN SALIR DE SU ESTUDIO",
                "¿Cómo probó que ninguna servía?",
                is_math=False,
                detail_color=GOLD,
                border_color=CYAN,
            )
        )
        self.wait_until(segs["body_1"]["start"])

        # --- BEAT 3: BODY 1 -> ABSTRACTION OVER REAL MAP TO 4 NODES & 7 EDGES ---
        self.set_header("NACEN LOS GRAFOS", r"4\ \text{Puntos} \cdot 7\ \text{Líneas}", eq_color=GOLD)
        self.swap_ded(
            make_card_ded(
                "BORRÓ CALLES Y EDIFICIOS",
                "Norte, Sur, Centro y Este = 4 nodos",
                is_math=False,
                detail_color=CYAN,
                border_color=GOLD,
            )
        )

        nodes_g = VGroup(
            make_g_node(pa, "N", CYAN),
            make_g_node(pb, "S", CYAN),
            make_g_node(pc, "C", GOLD),
            make_g_node(pd, "E", EMERALD),
        )
        curves_g = VGroup(*[
            VMobject(color=col, stroke_width=5.5).set_points_smoothly([p1, mid, p2])
            for p1, mid, p2, col in map_edge_specs
        ])
        self.art = VGroup(curves_g, nodes_g)
        self.play(FadeIn(nodes_g, scale=0.88), run_time=0.75)
        self.play(Create(curves_g), run_time=1.35)
        self.play(Indicate(nodes_g, color=WHITE, scale_factor=1.10), run_time=0.75)
        self.wait_until(segs["actor_scene"]["start"])

        # --- BEAT 4: ACTOR SCENE -> 29yo EULER SPEAKING (OPEN FACE) ---
        self.play_actor_beat(
            "LEONHARD EULER · 1736",
            "«CUENTA LAS LÍNEAS»",
            "LEONHARD EULER · 29 AÑOS",
            "IDEA CENTRAL",
            "«Reduce el mapa a puntos y líneas»",
            title_color=GOLD,
            border_color=CYAN,
            is_math_title=False,
        )
        self.wait_until(segs["re_hook_1"]["start"])

        # --- BEAT 5: RE-HOOK 1 -> NO BRUTE FORCE ---
        self.clear_art()
        self.set_header("LA REGLA MAESTRA", r"\text{Entrar} \text{ y } \text{Salir}", eq_color=GOLD)
        self.swap_ded(
            make_card_ded(
                "NO PROBÓ 5,040 CAMINOS",
                "Solo miró qué pasa en cada punto",
                is_math=False,
                detail_color=GOLD,
                border_color=GOLD,
            )
        )
        self.wait_until(segs["body_2"]["start"])

        # --- BEAT 6: BODY 2 -> PASS-THROUGH NEEDS EVEN DEGREE; MAX 2 ODD ---
        self.clear_art()
        self.set_header("PUNTO DE PASO = PAR", r"1\text{ Ent.} + 1\text{ Sal.} = 2", eq_color=EMERALD)
        self.swap_ded(
            make_card_ded(
                "MÁXIMO 2 PUNTOS IMPARES",
                "Solo donde empiezas y terminas",
                is_math=False,
                detail_color=EMERALD,
                border_color=EMERALD,
            )
        )

        ctr = np.array([X, 2.00, 0.0])
        lpt = np.array([X - 2.90, 2.00, 0.0])
        rpt = np.array([X + 2.90, 2.00, 0.0])
        in_arc = CurvedArrow(lpt, ctr + LEFT * 0.45, angle=-0.28, color=CYAN, stroke_width=6.0, tip_length=0.28)
        out_arc = CurvedArrow(ctr + RIGHT * 0.45, rpt, angle=-0.28, color=GOLD, stroke_width=6.0, tip_length=0.28)
        lbl_in = make_label("ENTRADA", size=25, color=CYAN).next_to(in_arc, UP, buff=0.22)
        lbl_out = make_label("SALIDA", size=25, color=GOLD).next_to(out_arc, UP, buff=0.22)
        node_v = make_g_node(ctr, "V", WHITE, radius=0.46)
        trav = Dot(lpt, radius=0.18, color=GOLD)
        note_e = make_formula(r"\text{Paso intermedio } \implies \text{grado PAR}", size=36, color=WHITE, max_width=6.2).move_to([X, 0.15, 0])

        self.art = VGroup(node_v, in_arc, out_arc, lbl_in, lbl_out, note_e)
        self.play(FadeIn(node_v), Create(in_arc), FadeIn(lbl_in), run_time=0.60)
        self.play(MoveAlongPath(trav, in_arc), run_time=0.65)
        self.play(Create(out_arc), FadeIn(lbl_out), run_time=0.55)
        self.play(MoveAlongPath(trav, out_arc), run_time=0.65)
        self.play(FadeOut(trav), FadeIn(note_e, shift=UP * 0.15), run_time=0.55)
        self.wait_until(segs["re_hook_2"]["start"])

        # --- BEAT 7: RE-HOOK 2 -> PENCIL & PAPER HOOK ---
        self.clear_art()
        self.set_header("PRUEBA DE UN SOLO TRAZO", "SIN LEVANTAR EL LÁPIZ", eq_color=GOLD, is_math=False)
        self.swap_ded(
            make_card_ded(
                "EJEMPLO CLÁSICO EN PAPEL",
                "Comprueba la regla en 5 segundos",
                is_math=False,
                detail_color=CYAN,
                border_color=GOLD,
            )
        )
        self.wait_until(segs["body_3"]["start"])

        # --- BEAT 8: BODY 3 -> SQUARE WITH 2 DIAGONALS (IMPOSSIBLE) VS HOUSE (POSSIBLE) ---
        self.clear_art()
        self.set_header("CUADRADO CON 2 DIAGONALES", r"4\ \text{Impares} \implies \text{IMPOSIBLE}", eq_color=RED)
        self.swap_ded(
            make_card_ded(
                "4 ESQUINAS CON GRADO 3",
                "Siempre queda 1 diagonal sin trazar",
                is_math=False,
                detail_color=RED,
                border_color=RED,
            )
        )

        # Part A: Square with 2 diagonals centered on drafting paper (Y around 1.75)
        sq_s = 1.45
        cx, cy = X, 1.75
        tl = np.array([cx - sq_s, cy + sq_s, 0.0])
        tr = np.array([cx + sq_s, cy + sq_s, 0.0])
        br = np.array([cx + sq_s, cy - sq_s, 0.0])
        bl = np.array([cx - sq_s, cy - sq_s, 0.0])

        sq_base = VGroup(
            Line(bl, tl, color="#64748B", stroke_width=4.5),
            Line(tl, tr, color="#64748B", stroke_width=4.5),
            Line(tr, br, color="#64748B", stroke_width=4.5),
            Line(br, bl, color="#64748B", stroke_width=4.5),
            Line(bl, tr, color="#64748B", stroke_width=4.5),
            Line(tl, br, color="#64748B", stroke_width=4.5),
        )
        sq_nodes = VGroup(
            make_deg_dot(tl, 3, RED),
            make_deg_dot(tr, 3, RED),
            make_deg_dot(br, 3, RED),
            make_deg_dot(bl, 3, RED),
        )
        pen = Dot(bl, radius=0.16, color=GOLD)
        self.art = VGroup(sq_base, sq_nodes, pen)
        self.play(Create(sq_base), FadeIn(sq_nodes, scale=1.15), FadeIn(pen), run_time=0.80)

        # Continuous failed trace: BL -> TL -> TR -> BR -> BL -> TR (leaves TL-BR missing!)
        fail_path = [(bl, tl), (tl, tr), (tr, br), (br, bl), (bl, tr)]
        drawn_sq = VGroup()
        self.art.add(drawn_sq)
        for p1, p2 in fail_path:
            ln = Line(p1, p2, color=CYAN, stroke_width=6.0)
            drawn_sq.add(ln)
            self.play(Create(ln), MoveAlongPath(pen, ln), run_time=0.45)

        miss_diag = Line(tl, br, color=RED, stroke_width=7.5)
        miss_tag = make_label("✗ FALTA ESTA LÍNEA", size=22, color=RED).move_to([cx, cy - sq_s - 0.52, 0])
        self.art.add(miss_diag, miss_tag)
        self.play(pen.animate.set_color(RED), Create(miss_diag), FadeIn(miss_tag), run_time=0.65)
        self.bring_to_front(sq_nodes)

        # Wait until "En cambio, la casita..." (~86.14s)
        self.wait_until(utt_time(segs["body_3"], 3, 0.55))

        # Part B: La Casita (2 odd nodes at bottom -> POSSIBLE!)
        self.clear_art()
        self.set_header("LA CASITA (SOBRE)", r"2\ \text{Impares} \implies \text{¡SÍ SALE!}", eq_color=EMERALD)
        self.swap_ded(
            make_card_ded(
                "SOLO 2 ESQUINAS IMPARES ABAJO",
                "Empiezas en una (3) y acabas en la otra (3)",
                is_math=False,
                detail_color=EMERALD,
                border_color=EMERALD,
            )
        )

        hw = 1.38
        h_bot = 0.25
        h_mid = 2.05
        h_top = 3.45
        p_bl = np.array([cx - hw, h_bot, 0.0])
        p_br = np.array([cx + hw, h_bot, 0.0])
        p_ml = np.array([cx - hw, h_mid, 0.0])
        p_mr = np.array([cx + hw, h_mid, 0.0])
        p_pk = np.array([cx, h_top, 0.0])

        house_base = VGroup(
            Line(p_bl, p_ml, color="#64748B", stroke_width=4.5),
            Line(p_ml, p_pk, color="#64748B", stroke_width=4.5),
            Line(p_pk, p_mr, color="#64748B", stroke_width=4.5),
            Line(p_mr, p_ml, color="#64748B", stroke_width=4.5),
            Line(p_ml, p_br, color="#64748B", stroke_width=4.5),
            Line(p_br, p_bl, color="#64748B", stroke_width=4.5),
            Line(p_bl, p_mr, color="#64748B", stroke_width=4.5),
            Line(p_mr, p_br, color="#64748B", stroke_width=4.5),
        )
        house_nodes = VGroup(
            make_deg_dot(p_pk, 2, CYAN),
            make_deg_dot(p_ml, 4, CYAN),
            make_deg_dot(p_mr, 4, CYAN),
            make_deg_dot(p_bl, 3, GOLD),
            make_deg_dot(p_br, 3, GOLD),
        )
        pen2 = Dot(p_bl, radius=0.16, color=GOLD)
        self.art = VGroup(house_base, house_nodes, pen2)
        self.play(FadeIn(house_base), FadeIn(house_nodes, scale=1.12), FadeIn(pen2), run_time=0.55)

        house_walk = [
            (p_bl, p_ml), (p_ml, p_pk), (p_pk, p_mr), (p_mr, p_ml),
            (p_ml, p_br), (p_br, p_bl), (p_bl, p_mr), (p_mr, p_br),
        ]
        drawn_h = VGroup()
        self.art.add(drawn_h)
        for p1, p2 in house_walk:
            ln = Line(p1, p2, color=EMERALD, stroke_width=6.5)
            drawn_h.add(ln)
            self.play(Create(ln), MoveAlongPath(pen2, ln), run_time=0.36)

        ok_tag = make_label("✓ 1 SOLO TRAZO COMPLETO", size=24, color=EMERALD).move_to([cx, -0.35, 0])
        self.art.add(ok_tag)
        self.play(FadeIn(ok_tag, scale=1.08), run_time=0.45)
        self.wait_until(segs["body_4"]["start"])

        # --- BEAT 9: BODY 4 -> KÖNIGSBERG (3,3,3,5) VERDICT + GLOBAL GPS/FLIGHTS ---
        self.clear_art()
        self.set_header("VEREDICTO KÖNIGSBERG", r"(3,\,3,\,3,\,5) \implies \text{IMPOSIBLE}", eq_color=RED)
        self.swap_ded(
            make_card_ded(
                "4 ZONAS IMPARES = IMPOSIBLE",
                "Hoy esa ley guía tu GPS, vuelos e internet",
                is_math=False,
                detail_color=CYAN,
                border_color=RED,
            )
        )

        edges_f = VGroup(*[
            VMobject(color="#94A3B8", stroke_width=4.6).set_points_smoothly([p1, mid, p2])
            for p1, mid, p2, _ in map_edge_specs
        ])
        na = make_g_node(pa, "3", RED, radius=0.38)
        nb = make_g_node(pb, "3", RED, radius=0.38)
        nc = make_g_node(pc, "5", RED, radius=0.42)
        nd = make_g_node(pd, "3", RED, radius=0.38)
        self.art = VGroup(edges_f, na, nb, nc, nd)
        self.play(Create(edges_f), run_time=0.55)
        for nd_obj in (na, nb, nd, nc):
            self.play(FadeIn(nd_obj, scale=1.18), run_time=0.34)
        self.play(Indicate(VGroup(na, nb, nc, nd), color=GOLD, scale_factor=1.14), run_time=0.55)
        self.wait_until(utt_time(segs["body_4"], 3, 0.55))
        # Clear map overlay cleanly as background shifts to modern global GPS globe
        self.clear_art()
        self.wait_until(segs["cta"]["start"])

        # --- BEAT 10: TRICKY CHALLENGE CTA ("A: Ventana" vs "B: Escudo con X") -> BRAND OUTRO ---
        self.clear_art()
        self.set_header("RETO DIFÍCIL · SIN LEVANTAR EL LÁPIZ", "¿CUÁL SÍ SE PUEDE?", eq_color=GOLD, is_math=False)
        self.swap_ded(
            make_card_ded(
                "CUENTA BIEN ANTES DE RESPONDER",
                "¿A (Ventana 4 cuadros) o B (Escudo con X)?",
                is_math=False,
                detail_color=GOLD,
                border_color=CYAN,
            )
        )

        # Figure A: 2x2 Window (Square + '+' cross) -> 4 hidden odd midpoints of degree 3 (Impossible!)
        acx, acy = X - 1.82, 1.80
        ar = 1.15
        a_tl = np.array([acx - ar, acy + ar, 0.0])
        a_tr = np.array([acx + ar, acy + ar, 0.0])
        a_br = np.array([acx + ar, acy - ar, 0.0])
        a_bl = np.array([acx - ar, acy - ar, 0.0])
        a_tm = np.array([acx, acy + ar, 0.0])
        a_bm = np.array([acx, acy - ar, 0.0])
        a_lm = np.array([acx - ar, acy, 0.0])
        a_rm = np.array([acx + ar, acy, 0.0])
        fig_a = VGroup(
            Line(a_tl, a_tr, color=GOLD, stroke_width=5.2),
            Line(a_tr, a_br, color=GOLD, stroke_width=5.2),
            Line(a_br, a_bl, color=GOLD, stroke_width=5.2),
            Line(a_bl, a_tl, color=GOLD, stroke_width=5.2),
            Line(a_tm, a_bm, color=GOLD, stroke_width=5.2),
            Line(a_lm, a_rm, color=GOLD, stroke_width=5.2),
        )
        lbl_a = make_label("FIGURA A", size=24, color=GOLD).move_to([acx, acy - 1.72, 0])

        # Figure B: Shield / Elongated Hexagon with internal X + bars -> ALL 7 nodes even (0 odd -> Possible!)
        bcx, bcy = X + 1.82, 1.80
        bw, bh = 1.05, 0.72
        b_tp = np.array([bcx, bcy + 1.38, 0.0])
        b_bp = np.array([bcx, bcy - 1.38, 0.0])
        b_ml = np.array([bcx - bw, bcy + bh, 0.0])
        b_mr = np.array([bcx + bw, bcy + bh, 0.0])
        b_bl = np.array([bcx - bw, bcy - bh, 0.0])
        b_br = np.array([bcx + bw, bcy - bh, 0.0])
        fig_b = VGroup(
            Line(b_tp, b_ml, color=CYAN, stroke_width=5.0),
            Line(b_tp, b_mr, color=CYAN, stroke_width=5.0),
            Line(b_ml, b_mr, color=CYAN, stroke_width=5.0),
            Line(b_ml, b_bl, color=CYAN, stroke_width=5.0),
            Line(b_mr, b_br, color=CYAN, stroke_width=5.0),
            Line(b_bl, b_br, color=CYAN, stroke_width=5.0),
            Line(b_bl, b_bp, color=CYAN, stroke_width=5.0),
            Line(b_br, b_bp, color=CYAN, stroke_width=5.0),
            Line(b_ml, b_br, color=EMERALD, stroke_width=4.8),
            Line(b_mr, b_bl, color=EMERALD, stroke_width=4.8),
        )
        lbl_b = make_label("FIGURA B", size=24, color=CYAN).move_to([bcx, acy - 1.72, 0])

        self.art = VGroup(fig_a, lbl_a, fig_b, lbl_b)
        self.play(
            Create(fig_a), FadeIn(lbl_a),
            Create(fig_b), FadeIn(lbl_b),
            run_time=1.0,
        )
        # Hold challenge on screen cleanly until final 3.4s, then show ZÉNIT MATEMÁTICA outro
        self.wait_until(max(float(self.time) + 0.5, total_dur - 3.45))

        self.play_cta_outro(
            total_dur,
            "DESAFÍO FINAL",
            "¿A o B?",
            "COMENTA TU RESPUESTA",
            "¿Cuál sí sale de un solo trazo?",
            hero_is_math=False,
        )
