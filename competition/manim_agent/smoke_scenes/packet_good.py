# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        nodes = [Circle(radius=0.55, color=BLUE).move_to([x, 0, 0]) for x in (-3, 0, 3)]
        labels = [Text(label, font_size=28).move_to(node) for label, node in zip("ABC", nodes, strict=True)]
        links = [Line(nodes[i].get_right(), nodes[i + 1].get_left(), color=GRAY) for i in (0, 1)]
        self.add(*nodes, *labels, *links)
        packet = Dot(nodes[0].get_center(), radius=0.17, color=RED).shift(UP * 0.9)
        self.add(packet)
        self.wait(0.25)
        for node in nodes[1:]:
            self.play(packet.animate.move_to(node.get_center() + UP * 0.9), run_time=1)
        packet.set_color("#00FF00")
        for node in reversed(nodes[:-1]):
            self.play(packet.animate.move_to(node.get_center() + UP * 0.9), run_time=1)
        self.wait(0.25)
