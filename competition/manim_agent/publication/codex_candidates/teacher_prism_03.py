from manim import *


class Main(Scene):
    def construct(self):
        mirror = Line(LEFT * 1.3 + DOWN * 1.2, RIGHT * 1.3 + UP * 1.2, color=GRAY, stroke_width=10).shift(RIGHT * 2)
        start = LEFT * 4 + DOWN * 2
        bounce = RIGHT * 2
        finish = RIGHT * 3.4 + UP * 3
        path_in = Line(start, bounce, color=YELLOW)
        path_out = Line(bounce, finish, color=YELLOW)
        dot = Dot(start, radius=0.12, color=YELLOW)
        self.play(Create(mirror), FadeIn(dot), run_time=1)
        self.play(Create(path_in), dot.animate.move_to(bounce), run_time=2)
        self.play(Create(path_out), dot.animate.move_to(finish), run_time=2)
        self.wait(1)
