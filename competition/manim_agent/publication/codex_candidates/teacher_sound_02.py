from manim import *


class Main(Scene):
    def construct(self):
        source = Triangle(color=BLUE).rotate(-PI / 2).scale(0.55).shift(LEFT * 4)
        label = Text("Source", font_size=28).next_to(source, DOWN)
        pulse1 = Circle(radius=0.25, color=YELLOW, stroke_width=7).move_to(source.get_right())
        pulse2 = Circle(radius=0.25, color=ORANGE, stroke_width=7).move_to(source.get_right())
        self.play(FadeIn(source), Write(label), run_time=1)
        self.add(pulse1)
        self.play(pulse1.animate.shift(RIGHT * 2.2), run_time=1.5)
        self.add(pulse2)
        self.play(pulse1.animate.shift(RIGHT * 2.2), pulse2.animate.shift(RIGHT * 2.2), run_time=1.5)
        self.play(pulse1.animate.shift(RIGHT * 1.4), pulse2.animate.shift(RIGHT * 1.4), run_time=1.5)
        self.wait(1)
