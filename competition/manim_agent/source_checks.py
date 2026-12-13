"""Credential-free source contract check used by GPU and local evaluations."""

import ast

FORBIDDEN_CALLS = {"ImageMobject", "SVGMobject", "MathTex", "Tex", "open", "exec", "eval", "compile", "__import__"}


def source_contract(source: str) -> dict:
    """Check syntax and declared Manim entry point, not visible animation quality."""
    if source.lstrip().startswith("```"):
        return {"pass": False, "reason": "Markdown fence"}
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {"pass": False, "reason": f"SyntaxError: {exc.msg}"}
    imports = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    if not imports or any(
        (isinstance(node, ast.ImportFrom) and node.module != "manim")
        or (isinstance(node, ast.Import) and any(alias.name != "manim" for alias in node.names))
        for node in imports
    ):
        return {"pass": False, "reason": "Import outside manim or no manim import"}
    scenes = [
        node for node in tree.body
        if isinstance(node, ast.ClassDef)
        and any(isinstance(base, ast.Name) and base.id == "Scene" for base in node.bases)
    ]
    if len(scenes) != 1 or scenes[0].name != "Main":
        return {"pass": False, "reason": "Expected exactly class Main(Scene)"}
    construct = [node for node in scenes[0].body if isinstance(node, ast.FunctionDef) and node.name == "construct"]
    if len(construct) != 1:
        return {"pass": False, "reason": "No construct method"}
    calls = [node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)]
    if FORBIDDEN_CALLS.intersection(calls):
        return {"pass": False, "reason": "External asset, dynamic code, or LaTeX call"}
    if not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "play" for node in ast.walk(construct[0])):
        return {"pass": False, "reason": "No animation play call"}
    return {"pass": True, "reason": "Source contract only; visible behavior unverified"}
