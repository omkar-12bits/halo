# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        values = [1, 3, 5, 7, 9, 11, 13]
        cells = VGroup(*[Square(side_length=0.8) for _ in values]).arrange(RIGHT, buff=0.05)
        labels = VGroup(*[Text(str(value), font_size=25).move_to(cell) for value, cell in zip(values, cells, strict=True)])
        target = Text("Target: 9", font_size=26).next_to(cells, UP)
        self.add(cells, labels, target)
        focus = SurroundingRectangle(cells, color=YELLOW)
        self.add(focus)
        self.play(cells[:3].animate.set_color(RED), Transform(focus, SurroundingRectangle(cells[3:], color=YELLOW)), run_time=1.5)
        self.play(cells[3].animate.set_color(RED), Transform(focus, SurroundingRectangle(cells[4:5], color=YELLOW)), run_time=1.5)
        self.play(cells[4].animate.set_color(GREEN), run_time=0.5)
        self.wait(2)
