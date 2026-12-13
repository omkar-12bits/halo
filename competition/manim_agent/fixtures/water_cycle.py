# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        lake = Ellipse(width=4, height=0.7, color=BLUE, fill_opacity=0.5).shift(DOWN * 2)
        cloud = VGroup(*[Circle(radius=0.55, color=WHITE, fill_opacity=0.8).shift(UP * 2 + RIGHT * x) for x in (-0.6, 0, 0.6)])
        drop = Dot(lake.get_top(), color=BLUE, radius=0.16)
        self.add(lake, cloud, drop)
        self.play(drop.animate.move_to(cloud.get_bottom()), run_time=2)
        self.play(drop.animate.move_to(lake.get_top()), run_time=2)
        self.wait(1)
