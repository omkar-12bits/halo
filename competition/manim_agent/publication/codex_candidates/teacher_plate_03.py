from manim import *


class Main(Scene):
    def construct(self):
        left = Rectangle(width=3.2, height=1.4, color=BLUE).set_fill(BLUE_D, opacity=1).shift(LEFT * 3 + DOWN * 1)
        right = Rectangle(width=3.2, height=1.4, color=ORANGE).set_fill(ORANGE, opacity=0.6).shift(RIGHT * 3 + DOWN * 1)
        mountain = Triangle(color=GRAY).set_fill(GRAY, opacity=1).scale(0.1).move_to(DOWN * 0.15)
        self.play(FadeIn(left), FadeIn(right), run_time=1)
        self.play(left.animate.shift(RIGHT * 1.35), right.animate.shift(LEFT * 1.35), run_time=2.5)
        self.play(mountain.animate.scale(10).shift(UP * 0.5), run_time=2)
        self.wait(1)
