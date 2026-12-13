from manim import *


class Main(Scene):
    def construct(self):
        names = ("Producer", "Consumer", "Decomposer")
        colors = (GREEN, YELLOW, BLUE)
        nodes = VGroup(*[Circle(radius=0.75, color=color).shift(RIGHT * (i - 1) * 3.6) for i, color in enumerate(colors)])
        labels = VGroup(*[Text(name, font_size=25).move_to(node) for name, node in zip(names, nodes, strict=True)])
        arrows = VGroup(
            Arrow(nodes[0].get_right(), nodes[1].get_left(), buff=0.15, color=WHITE),
            Arrow(nodes[1].get_right(), nodes[2].get_left(), buff=0.15, color=WHITE),
        )
        marker = Dot(nodes[0].get_center(), color=RED, radius=0.11)
        self.play(FadeIn(nodes), Write(labels), run_time=1.5)
        self.add(marker)
        for arrow, node in zip(arrows, nodes[1:], strict=True):
            self.play(Create(arrow), marker.animate.move_to(node.get_center()), run_time=1.6)
        self.wait(1)
