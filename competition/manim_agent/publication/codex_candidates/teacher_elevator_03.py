from manim import *


class Main(Scene):
    def construct(self):
        floors = VGroup(*[Line(LEFT * 2, RIGHT * 2).shift(UP * y) for y in (-2, 0, 2)])
        labels = VGroup(*[Text(str(number), font_size=28).next_to(line, LEFT) for number, line in zip((1, 2, 3), floors, strict=True)])
        car = Rectangle(width=1.2, height=0.9, color=BLUE).set_fill(BLUE_D, opacity=1).move_to(UP * 2.45)
        self.play(Create(floors), Write(labels), FadeIn(car), run_time=1)
        self.play(car.animate.move_to(UP * 0.45), run_time=2)
        self.wait(1)
        self.play(car.animate.move_to(DOWN * 1.55), run_time=2)
        self.wait(1)
