# ruff: noqa: F403, F405
from manim import *


class Main(Scene):
    def construct(self):
        wire = Rectangle(width=6, height=3, color=WHITE)
        battery_icon = VGroup(Line(UP * 0.4, DOWN * 0.4), Line(UP * 0.25, DOWN * 0.25)).arrange(RIGHT, buff=0.13).move_to(LEFT * 3)
        battery = Text("Battery", font_size=25).next_to(battery_icon, LEFT)
        switch = Text("Switch", font_size=25).move_to(UP * 1.5)
        lamp = Circle(radius=0.4, color=YELLOW).move_to(RIGHT * 3)
        charge = Dot(wire.get_corner(DL), color=YELLOW, radius=0.12)
        self.add(wire, battery_icon, battery, switch, lamp, charge)
        self.play(switch.animate.set_color(GREEN), run_time=1)
        self.play(lamp.animate.set_fill(YELLOW, opacity=1), run_time=1)
        for corner in (UL, UR, DR, DL):
            self.play(charge.animate.move_to(wire.get_corner(corner)), run_time=0.7)
        self.wait(0.5)
