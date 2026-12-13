from manim import *


class Main(Scene):
    def construct(self):
        cpu = Square(side_length=1.5, color=BLUE).shift(LEFT * 4)
        cache = Square(side_length=1.5, color=GREEN)
        memory = Square(side_length=1.5, color=GRAY).shift(RIGHT * 4)
        labels = VGroup(Text("CPU", font_size=30).move_to(cpu), Text("Cache", font_size=28).move_to(cache), Text("Memory", font_size=24).move_to(memory))
        request = Arrow(cpu.get_right(), cache.get_left(), buff=0.1, color=YELLOW)
        response = Arrow(cache.get_left() + DOWN * 0.45, cpu.get_right() + DOWN * 0.45, buff=0.1, color=GREEN)
        hit = Text("HIT", font_size=32, color=GREEN).next_to(cache, UP)
        self.play(FadeIn(cpu, cache, memory), Write(labels), run_time=1)
        self.play(Create(request), run_time=1.5)
        self.play(Write(hit), Create(response), run_time=1.5)
        self.wait(2)
