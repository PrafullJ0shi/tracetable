"""A tiny program model with its own interpreter.

The interpreter here is independent of CPython. It produces the expected trace.
The test suite then runs the rendered source through real CPython and compares.

Row rule: one row per executed simple statement (assignment, print) and one row
per loop iteration of a ``for`` header (the loop variable being set).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Union

# ---- expressions -----------------------------------------------------------


@dataclass(frozen=True)
class Num:
    v: int


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Bin:
    op: str  # + - * // %
    a: "Expr"
    b: "Expr"


@dataclass(frozen=True)
class Cmp:
    op: str  # < <= > >= == !=
    a: "Expr"
    b: "Expr"


Expr = Union[Num, Var, Bin, Cmp]

_PREC = {"+": 1, "-": 1, "*": 2, "//": 2, "%": 2}


def render_expr(e: Expr, parent: int = 0, right: bool = False) -> str:
    if isinstance(e, Num):
        return str(e.v)
    if isinstance(e, Var):
        return e.name
    if isinstance(e, Cmp):
        return f"{render_expr(e.a)} {e.op} {render_expr(e.b)}"
    p = _PREC[e.op]
    s = f"{render_expr(e.a, p)} {e.op} {render_expr(e.b, p, True)}"
    if p < parent or (p == parent and right):
        return f"({s})"
    return s


def eval_expr(e: Expr, env: dict) -> int | bool:
    if isinstance(e, Num):
        return e.v
    if isinstance(e, Var):
        return env[e.name]
    a, b = eval_expr(e.a, env), eval_expr(e.b, env)
    op = e.op
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "//":
        return a // b
    if op == "%":
        return a % b
    return {
        "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b, "==": a == b, "!=": a != b,
    }[op]


# ---- statements ------------------------------------------------------------


@dataclass
class Assign:
    name: str
    expr: Expr


@dataclass
class Print:
    exprs: list


@dataclass
class For:
    var: str
    start: int
    stop: int
    step: int
    body: list


@dataclass
class While:
    cond: Cmp
    body: list


@dataclass
class If:
    cond: Cmp
    body: list
    orelse: list = field(default_factory=list)


Stmt = Union[Assign, Print, For, While, If]


# ---- rendering -------------------------------------------------------------


def render(prog: list) -> tuple[list[str], dict[int, int]]:
    """Return source lines and a map from statement id to 1-based line number."""
    lines: list[str] = []
    linemap: dict[int, int] = {}

    def emit(stmts, depth):
        pad = "    " * depth
        for s in stmts:
            linemap[id(s)] = len(lines) + 1
            if isinstance(s, Assign):
                lines.append(f"{pad}{s.name} = {render_expr(s.expr)}")
            elif isinstance(s, Print):
                lines.append(f"{pad}print({', '.join(render_expr(x) for x in s.exprs)})")
            elif isinstance(s, For):
                if s.step == 1 and s.start == 0:
                    rng = f"range({s.stop})"
                elif s.step == 1:
                    rng = f"range({s.start}, {s.stop})"
                else:
                    rng = f"range({s.start}, {s.stop}, {s.step})"
                lines.append(f"{pad}for {s.var} in {rng}:")
                emit(s.body, depth + 1)
            elif isinstance(s, While):
                lines.append(f"{pad}while {render_expr(s.cond)}:")
                emit(s.body, depth + 1)
            elif isinstance(s, If):
                lines.append(f"{pad}if {render_expr(s.cond)}:")
                emit(s.body, depth + 1)
                if s.orelse:
                    lines.append(f"{pad}else:")
                    emit(s.orelse, depth + 1)

    emit(prog, 0)
    return lines, linemap


# ---- interpreter -----------------------------------------------------------


class StepLimit(Exception):
    pass


def run(prog: list, max_steps: int = 60) -> dict:
    """Interpret ``prog``. Returns lines, rows and the final output text.

    Each row: {"line": int, "vars": {name: value after step}, "out": text printed so far}
    """
    lines, linemap = render(prog)
    env: dict = {}
    rows: list = []
    out: list[str] = []
    loops = 0

    def snap(stmt):
        if len(rows) >= max_steps:
            raise StepLimit
        rows.append({"line": linemap[id(stmt)], "vars": dict(env), "out": "".join(out)})

    def exec_block(stmts):
        nonlocal loops
        for s in stmts:
            if isinstance(s, Assign):
                env[s.name] = eval_expr(s.expr, env)
                snap(s)
            elif isinstance(s, Print):
                out.append(" ".join(str(eval_expr(x, env)) for x in s.exprs) + "\n")
                snap(s)
            elif isinstance(s, For):
                for v in range(s.start, s.stop, s.step):
                    env[s.var] = v
                    snap(s)
                    exec_block(s.body)
            elif isinstance(s, While):
                while eval_expr(s.cond, env):
                    loops += 1
                    if loops > 200:
                        raise StepLimit
                    exec_block(s.body)
            elif isinstance(s, If):
                exec_block(s.body if eval_expr(s.cond, env) else s.orelse)

    exec_block(prog)
    return {"lines": lines, "rows": rows, "output": "".join(out)}
