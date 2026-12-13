# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        boxes = VGroup(*[Square(side_length=1.1).move_to([x, 0, 0]) for x in (-2, 0, 2)])
        title = Text("Queue", font_size=30).next_to(boxes, UP)
        jobs = VGroup(*[Text(s, font_size=28, color=color).move_to(box) for s, color, box in zip("ABC", (BLUE, BLUE, RED), boxes, strict=True)])
        self.add(boxes, title)
        for job in jobs:
            self.play(FadeIn(job), run_time=0.7)
        self.play(jobs[0].animate.shift(RIGHT * 5), run_time=1)
        self.play(FadeOut(jobs[0]), run_time=0.3)
        self.wait(1.5)
