from manim import *


class Main(Scene):
    def construct(self):
        magnet = RoundedRectangle(width=3.6, height=0.9, corner_radius=0.12).set_fill(GRAY_D, opacity=1)
        north = Text("N", color=RED).move_to(magnet.get_left() + RIGHT * 0.6)
        south = Text("S", color=BLUE).move_to(magnet.get_right() + LEFT * 0.6)
        arrows = VGroup(
            CurvedArrow(magnet.get_left() + UP * 0.15, UP * 1.6 + LEFT * 0.8, angle=-PI / 3, color=YELLOW),
            Arrow(UP * 1.6 + LEFT * 0.7, UP * 1.6 + RIGHT * 0.7, color=YELLOW),
            CurvedArrow(UP * 1.6 + RIGHT * 0.8, magnet.get_right() + UP * 0.15, angle=-PI / 3, color=YELLOW),
        )
        self.play(FadeIn(magnet), Write(north), Write(south), run_time=1)
        for arrow in arrows:
            self.play(Create(arrow), run_time=1.2)
        self.wait(1)
