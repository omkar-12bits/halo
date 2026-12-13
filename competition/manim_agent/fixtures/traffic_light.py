# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        housing = RoundedRectangle(width=1.4, height=3.8, color=WHITE, fill_color=GRAY_E, fill_opacity=1)
        lamps = VGroup(*[Circle(radius=0.42, color=c, fill_color=c, fill_opacity=0.15) for c in (RED, ORANGE, GREEN)]).arrange(DOWN, buff=0.25)
        self.add(housing, lamps)
        for lamp in lamps:
            self.play(lamp.animate.set_fill(opacity=1), run_time=0.5)
            self.wait(0.7)
            self.play(lamp.animate.set_fill(opacity=0.15), run_time=0.3)
        self.wait(1)
