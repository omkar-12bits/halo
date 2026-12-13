from manim import *


class Main(Scene):
    def construct(self):
        source = Dot(LEFT * 4, radius=0.2, color=BLUE)
        wall = Line(UP * 2, DOWN * 2, color=GRAY).shift(RIGHT * 4)
        outgoing = Circle(radius=0.23, color=YELLOW, stroke_width=7).move_to(source)
        returning = Circle(radius=0.23, color=ORANGE, stroke_width=7).move_to(wall)
        self.play(FadeIn(source), Create(wall), Write(Text("Source", font_size=26).next_to(source, DOWN)), Write(Text("Wall", font_size=26).next_to(wall, DOWN)), run_time=1)
        self.add(outgoing)
        self.play(outgoing.animate.move_to(wall.get_center()), run_time=2.5)
        self.play(FadeOut(outgoing), FadeIn(returning), run_time=0.5)
        self.play(returning.animate.move_to(source.get_center()), run_time=2.5)
        self.wait(1)
