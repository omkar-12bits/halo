from manim import *


class Main(Scene):
    def construct(self):
        magnet = RoundedRectangle(width=3.5, height=1, corner_radius=0.1).set_fill(GRAY_D, opacity=1).shift(LEFT * 1.6)
        north = Text("N", color=RED).move_to(magnet.get_left() + RIGHT * 0.5)
        south = Text("S", color=BLUE).move_to(magnet.get_right() + LEFT * 0.5)
        filing = Line(UP * 0.2, DOWN * 0.2, color=YELLOW, stroke_width=8).move_to(RIGHT * 3)
        target = magnet.get_left() + RIGHT * 0.1
        self.play(FadeIn(magnet), Write(north), Write(south), FadeIn(filing), run_time=1)
        self.play(filing.animate.move_to(target + UP * 0.2).rotate(PI / 2), run_time=3)
        self.play(Indicate(north, color=YELLOW), run_time=1)
        self.wait(1)
