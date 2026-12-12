"""Shared full-screen 9:16 Zénit ManimCE base classes and typography helpers (per AGENTS.md)."""

from __future__ import annotations

import numpy as np
from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_opacity = 0.0

X = -0.20
W_CARD = 7.0
BG_PANEL = "#080D1B"
GOLD = "#FFD426"
CYAN = "#38BDF8"
EMERALD = "#34D399"
RED = "#F43F5E"
WHITE = "#FFFFFF"
MUTED = "#E2E8F0"
BORDER = "#2A3A55"


def make_panel(
    y_center: float,
    height: float,
    border_color: str = BORDER,
    width: float = W_CARD,
    fill_color: str = BG_PANEL,
    fill_opacity: float = 0.86,
) -> RoundedRectangle:
    return RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.22,
        stroke_color=border_color,
        stroke_width=2.8,
        fill_color=fill_color,
        fill_opacity=fill_opacity,
    ).move_to([X, y_center, 0])


def make_label(
    text: str,
    size: int = 25,
    color: str = CYAN,
    max_width: float | None = None,
    line_spacing: float = 1.15,
) -> Text:
    mob = Text(text, font="Segoe UI", font_size=size, weight=BOLD, color=color, line_spacing=line_spacing)
    if max_width is not None and mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def make_formula(
    tex: str,
    size: int = 50,
    color: str = WHITE,
    max_width: float | None = None,
) -> MathTex:
    mob = MathTex(tex, font_size=size, color=color, stroke_width=1.35)
    if max_width is not None and mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def make_floating_pill(
    text: str,
    color: str = CYAN,
    *,
    width: float = 6.2,
    height: float = 0.54,
    font_sz: int = 23,
) -> VGroup:
    lbl = make_label(text, size=font_sz, color=color, max_width=width - 0.5)
    bg = RoundedRectangle(
        width=min(width, lbl.width + 0.56),
        height=height,
        corner_radius=height / 2,
        stroke_color=color,
        stroke_width=2.2,
        fill_color=BG_PANEL,
        fill_opacity=0.82,
    )
    lbl.move_to(bg)
    return VGroup(bg, lbl)


def make_hero_tex(tex: str, color: str = GOLD, font_sz: int = 50, *, is_math: bool = True) -> VGroup:
    if is_math:
        mob = make_formula(tex, size=font_sz, color=color, max_width=6.4)
    else:
        mob = make_label(tex, size=min(font_sz, 34), color=color, max_width=6.3)
    bg = RoundedRectangle(
        width=min(6.9, mob.width + 0.65),
        height=max(0.92, mob.height + 0.38),
        corner_radius=0.22,
        stroke_color=color,
        stroke_width=2.4,
        fill_color=BG_PANEL,
        fill_opacity=0.76,
    )
    mob.move_to(bg)
    return VGroup(bg, mob)


def make_status_ribbon(
    tag: str,
    detail: str,
    color: str = GOLD,
    y_pos: float = -1.72,
    *,
    is_math_detail: bool = False,
) -> VGroup:
    bg = RoundedRectangle(
        width=6.8,
        height=0.88,
        corner_radius=0.18,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=BG_PANEL,
        fill_opacity=0.84,
    ).move_to([X, y_pos, 0])
    dot = Dot(radius=0.09, color=color).move_to([X - 3.05, y_pos, 0])
    t1 = make_label(tag, size=22, color=color, max_width=5.8).next_to(dot, RIGHT, buff=0.18).shift(UP * 0.16)
    if is_math_detail:
        t2 = make_formula(detail, size=28, color=WHITE, max_width=5.8).next_to(dot, RIGHT, buff=0.18).shift(DOWN * 0.18)
    else:
        t2 = make_label(detail, size=20, color=WHITE, max_width=5.8).next_to(dot, RIGHT, buff=0.18).shift(DOWN * 0.18)
    return VGroup(bg, dot, t1, t2)


def utt_time(seg: dict, idx: int, fallback_frac: float = 0.0) -> float:
    utts = seg.get("utterances") or []
    if 0 <= idx < len(utts):
        return float(utts[idx]["start"])
    st = float(seg["start"])
    en = float(seg["end"])
    return st + (en - st) * fallback_frac


def make_card_ded(
    heading: str,
    detail: str,
    *,
    is_math: bool = True,
    detail_color: str = GOLD,
    border_color: str = BORDER,
) -> VGroup:
    """Mini-documentary compact lower-third ribbon leaving captions zone below completely clean."""
    return make_status_ribbon(
        heading,
        detail,
        border_color if border_color != BORDER else detail_color,
        y_pos=-1.72,
        is_math_detail=is_math,
    )


class ZenitFullScene(Scene):
    """Full-canvas 9:16 scene enforcing Zénit safe zones, dynamic card swaps, and CTA-only outro."""

    def setup_state(self) -> None:
        self.header = None
        self.card_ded = None
        self.art = VGroup()

    def wait_until(self, target_t: float) -> None:
        dt = float(target_t) - float(self.time)
        if dt > 1.0 / config.frame_rate:
            self.wait(dt)

    def swap_ded(self, card: VGroup) -> None:
        if getattr(self, "card_ded", None) is not None:
            self.remove(self.card_ded)
        self.card_ded = card
        self.add(self.card_ded)

    def clear_art(self) -> None:
        keep = {id(m) for m in (getattr(self, "header", None), getattr(self, "card_ded", None)) if m is not None}
        for m in list(self.mobjects):
            if id(m) not in keep:
                self.remove(m)
        self.art = VGroup()

    def set_header(
        self,
        topic: str,
        eq_or_title: str,
        eq_color: str = GOLD,
        *,
        is_math: bool = True,
        eq_size: int = 50,
    ) -> None:
        if getattr(self, "header", None) is not None:
            self.remove(self.header)
        badge = make_floating_pill(topic, CYAN, width=6.4, height=0.50, font_sz=22).move_to([X, 6.68, 0])
        hero = make_hero_tex(eq_or_title, eq_color, eq_size, is_math=is_math).move_to([X, 5.42, 0])
        self.header = VGroup(badge, hero)
        self.add(self.header)

    def play_actor_beat(
        self,
        topic: str,
        title: str,
        speaker_badge: str,
        ded_head: str,
        ded_body: str,
        *,
        title_color: str = GOLD,
        border_color: str = GOLD,
        is_math_title: bool = False,
    ) -> None:
        """Keep center Y in [-1.0, +5.2] 100% open over the historical character's face."""
        self.clear_art()
        if getattr(self, "header", None) is not None:
            self.remove(self.header)
            self.header = None
        if getattr(self, "card_ded", None) is not None:
            self.remove(self.card_ded)
            self.card_ded = None
        top_pill = make_floating_pill(topic, title_color, width=6.4, height=0.54, font_sz=22).move_to([X, 6.65, 0])
        bot_pill = make_floating_pill(f"● {speaker_badge}", border_color, width=6.4, height=0.58, font_sz=21).move_to([X, -1.55, 0])
        self.header = VGroup(top_pill)
        self.add(self.header)
        self.art = VGroup(bot_pill)
        self.play(FadeIn(bot_pill, shift=UP * 0.10), run_time=0.45)

    def play_cta_outro(
        self,
        total_dur: float,
        cta_topic: str,
        cta_hero: str,
        card_head: str,
        card_body: str,
        *,
        hero_is_math: bool = True,
        card_is_math: bool = False,
    ) -> None:
        """Render final ZÉNIT MATEMÁTICA brand outro strictly in the CTA beat (per AGENTS.md)."""
        self.clear_art()
        self.set_header(cta_topic, cta_hero, eq_color=GOLD, is_math=hero_is_math)
        self.swap_ded(
            make_card_ded(
                card_head,
                card_body,
                is_math=card_is_math,
                detail_color=GOLD,
                border_color=GOLD,
            )
        )

        brand_bg = RoundedRectangle(
            width=6.8,
            height=2.65,
            corner_radius=0.24,
            color=CYAN,
            fill_color="#07192E",
            fill_opacity=0.92,
            stroke_width=3.0,
        ).move_to([X, 1.55, 0])
        star = RegularPolygon(n=6, radius=0.48, color=GOLD, stroke_width=3.5).move_to([X, 2.20, 0])
        brand_txt = make_label("ZÉNIT MATEMÁTICA", size=40, color=WHITE, max_width=6.2).move_to([X, 1.18, 0])
        sub_txt = make_label("Aprende viendo el porqué", size=25, color=CYAN, max_width=6.0).move_to([X, 0.58, 0])

        self.art = VGroup(brand_bg, star, brand_txt, sub_txt)
        self.play(FadeIn(brand_bg), Create(star), FadeIn(brand_txt), FadeIn(sub_txt), run_time=0.85)
        self.play(Rotate(star, angle=PI / 3), run_time=2.4)
        self.wait_until(total_dur + 0.15)
