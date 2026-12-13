# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        wire = Rectangle(width=6, height=3, color=WHITE)
        battery = Text("Battery", font_size=25).move_to(LEFT * 3)
        switch = Text("Switch", font_size=25).move_to(UP * 1.5)
        lamp = Circle(radius=0.4, color=YELLOW).move_to(RIGHT * 3)
        self.add(wire, battery, switch, lamp)
        self.play(switch.animate.set_color(GREEN), run_time=1)
        self.play(lamp.animate.set_fill(YELLOW, opacity=1), run_time=1)
        self.wait(3)
