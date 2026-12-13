# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        nodes = VGroup(*[Circle(radius=0.5, color=BLUE).move_to([x, 0, 0]) for x in (-3, 0, 3)])
        labels = VGroup(*[Text(s, font_size=28).move_to(n) for s, n in zip("ABC", nodes, strict=True)])
        self.add(nodes, labels)
        packet = Dot(nodes[0].get_center() + UP, color=RED)
        self.add(packet)
        for node in nodes[1:]:
            self.play(packet.animate.move_to(node.get_center() + UP), run_time=1)
        packet.set_color(GREEN)
        for node in reversed(nodes[:-1]):
            self.play(packet.animate.move_to(node.get_center() + UP), run_time=1)
        self.wait(1)
