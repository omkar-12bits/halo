# Manim scene output contract

For each creation brief or edit request, return only a complete Python program. It must import from `manim`, define exactly one renderable `class Main(Scene)`, and use public Manim Community APIs. An edit includes the previous program as context and requires a complete replacement program. Preserve all visible objects, labels, colors, positions and timing that the request does not change.

Use the Cairo renderer, `Text`, ordinary installed fonts, and built-in geometric shapes and arrows. Target 5–15 seconds unless the brief gives another duration. Use geometry for sketch-like diagrams. Do not rely on external assets, LaTeX, narration, network access, files outside the program, or non-Manim packages. The program must run without credentials. Do not wrap it in Markdown fences or explanatory text.

The primary evaluation counts a brief as successful only when its first generated program renders and passes every predeclared visible-behavior check. Creation and edit results are reported separately. An edit also has preservation checks against its fixed starting program. Rendering alone, static code inspection and a visual judge's label are separate observations.
