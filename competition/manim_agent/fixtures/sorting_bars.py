# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        heights = [2.5, 1.2, 3.2, 1.8]
        bars = VGroup(*[Rectangle(width=0.7, height=h, color=BLUE, fill_opacity=0.8) for h in heights])
        bars.arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        self.add(bars)
        self.play(bars[0].animate.set_color(YELLOW), bars[1].animate.set_color(YELLOW), run_time=0.5)
        self.play(bars[0].animate.move_to(bars[1].get_center()), bars[1].animate.move_to(bars[0].get_center()), run_time=1)
        self.wait(3.5)
