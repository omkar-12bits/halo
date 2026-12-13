from manim import *


class Main(Scene):
    def construct(self):
        prism = Polygon(LEFT * 1.3 + DOWN * 1.2, RIGHT * 1.3 + DOWN * 1.2, UP * 1.5, color=WHITE)
        incoming = Line(LEFT * 5 + UP * 0.2, LEFT * 0.8 + UP * 0.2, color=RED, stroke_width=6)
        inside = Line(LEFT * 0.8 + UP * 0.2, RIGHT * 0.65 + DOWN * 0.25, color=RED, stroke_width=6)
        outgoing = Line(RIGHT * 0.65 + DOWN * 0.25, RIGHT * 5 + DOWN * 1.25, color=RED, stroke_width=6)
        self.play(Create(prism), run_time=1)
        self.play(Create(incoming), run_time=1.5)
        self.play(Create(inside), run_time=1.5)
        self.play(Create(outgoing), run_time=1.5)
        self.wait(1)
