# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        line = Line(LEFT * 4, RIGHT * 4)
        points = [LEFT * 3, ORIGIN, RIGHT * 3]
        names = ["Start", "Build", "Finish"]
        self.add(line)
        for point, name in zip(points, names, strict=True):
            self.add(Dot(point), Text(name, font_size=25).next_to(point, DOWN))
        marker = Triangle(color=YELLOW).scale(0.2).move_to(points[0] + UP * 0.7)
        self.add(marker)
        for point in points[1:]:
            self.play(marker.animate.move_to(point + UP * 0.7), run_time=1.5)
        self.wait(2)
