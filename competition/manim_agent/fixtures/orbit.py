# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        star = Circle(radius=0.45, color=YELLOW, fill_opacity=1)
        track = Circle(radius=2.2, color=GRAY)
        theta = ValueTracker(0)
        planet = always_redraw(lambda: Dot(track.point_at_angle(theta.get_value()), color=BLUE, radius=0.2))
        self.add(star, track, planet)
        self.play(theta.animate.set_value(-TAU), run_time=4, rate_func=linear)
        self.wait(1)
