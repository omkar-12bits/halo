from manim import *


class Main(Scene):
    def construct(self):
        fuel = RoundedRectangle(width=2.2, height=1.3, corner_radius=0.1, color=GRAY).set_fill(GRAY_D, opacity=1).shift(LEFT * 3)
        fuel_label = Text("Fuel", font_size=30).move_to(fuel)
        cloud = Ellipse(width=3.2, height=1.5, color=WHITE).set_fill(GRAY, opacity=0.5).shift(RIGHT * 3)
        cloud_label = Text("Emissions", font_size=25).move_to(cloud)
        flame = Polygon(
            LEFT * 0.35 + DOWN * 0.4,
            LEFT * 0.15 + UP * 0.15,
            ORIGIN + UP * 0.55,
            RIGHT * 0.15 + UP * 0.1,
            RIGHT * 0.35 + DOWN * 0.4,
            color=ORANGE,
        ).set_fill(ORANGE, opacity=1).next_to(fuel, UP)
        carbon = Dot(fuel.get_center(), color=GREEN, radius=0.15)
        self.play(FadeIn(fuel, cloud), Write(fuel_label), Write(cloud_label), run_time=1.2)
        self.play(FadeIn(flame), run_time=1)
        self.add(carbon)
        self.play(carbon.animate.move_to(cloud.get_center()), run_time=2.5)
        self.wait(1)
