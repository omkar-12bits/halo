# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        heights = [2.5, 1.2, 3.2, 1.8]
        bars = VGroup(*[Rectangle(width=0.7, height=h, color=BLUE, fill_opacity=0.8) for h in heights])
        bars.arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        self.add(bars)
        for left, right in ((bars[0], bars[1]), (bars[2], bars[3]), (bars[0], bars[3])):
            self.play(left.animate.set_color(YELLOW), right.animate.set_color(YELLOW), run_time=0.3)
            left_x, right_x = left.get_x(), right.get_x()
            self.play(left.animate.set_x(right_x), right.animate.set_x(left_x), run_time=0.8)
            self.play(left.animate.set_color(BLUE), right.animate.set_color(BLUE), run_time=0.2)
        self.wait(1.1)
