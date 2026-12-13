# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        pivot = UP * 2
        bob = Dot(pivot + LEFT * 2 + DOWN * 1.5, color=YELLOW, radius=0.18)
        rod = always_redraw(lambda: Line(pivot, bob.get_center()))
        self.add(Dot(pivot, color=WHITE), rod, bob)
        self.play(bob.animate.move_to(pivot + RIGHT * 2 + DOWN * 1.5), run_time=2)
        self.play(bob.animate.move_to(pivot + LEFT * 2 + DOWN * 1.5), run_time=2)
        self.wait(1)
