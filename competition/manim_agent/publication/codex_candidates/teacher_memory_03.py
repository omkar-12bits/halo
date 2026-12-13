from manim import *


class Main(Scene):
    def construct(self):
        cpu = Square(side_length=1.5, color=BLUE).shift(LEFT * 4)
        cache = Square(side_length=2.3, color=GREEN)
        memory = Square(side_length=1.5, color=GRAY).shift(RIGHT * 4)
        labels = VGroup(Text("CPU", font_size=28).move_to(cpu), Text("Cache", font_size=28).next_to(cache, UP), Text("Memory", font_size=24).move_to(memory))
        old = Square(side_length=0.7, color=YELLOW).set_fill(YELLOW, opacity=0.7).move_to(cache)
        new = Square(side_length=0.7, color=ORANGE).set_fill(ORANGE, opacity=0.7).move_to(memory)
        self.play(FadeIn(cpu, cache, memory), Write(labels), FadeIn(old), FadeIn(new), run_time=1)
        self.play(old.animate.shift(UP * 2.2), run_time=1.5)
        self.play(FadeOut(old), run_time=0.5)
        self.play(new.animate.move_to(cache.get_center()), run_time=1.5)
        self.wait(1.5)
