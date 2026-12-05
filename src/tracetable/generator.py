"""Seeded generator of short, traceable programs in three levels."""
from __future__ import annotations

import random

from .model import (Assign, Bin, Cmp, For, If, Num, Print, Var, While, run)

MAX_ROWS = 16
MIN_ROWS = 4


def _n(v):
    return Num(v)


def _v(name):
    return Var(name)


def _b(op, a, b):
    return Bin(op, a, b)


def _level1(r: random.Random):
    a, b = r.randint(2, 9), r.randint(2, 9)
    ops = r.sample(["+", "-", "*"], 2)
    k = r.randint(2, 5)
    prog = [
        Assign("a", _n(a)),
        Assign("b", _n(b)),
        Assign("c", _b(ops[0], _v("a"), _v("b"))),
        Assign("a", _b(ops[1], _b("*", _v("c"), _n(k)), _v("a"))),
    ]
    if r.random() < 0.5:
        prog.append(Assign("b", _b("%", _v("a"), _n(r.randint(3, 7)))))
    if r.random() < 0.5:
        prog.append(Assign("c", _b("//", _v("a"), _n(r.randint(2, 4)))))
    prog.append(Print([_v("a"), _v("b"), _v("c")]))
    return prog


def _level2(r: random.Random):
    kind = r.choice(["sum", "count", "alt", "fib"])
    if kind == "sum":
        start, stop = r.randint(0, 3), r.randint(5, 8)
        k = r.randint(1, 3)
        return [
            Assign("total", _n(0)),
            For("i", start, stop, r.choice([1, 1, 2]),
                [Assign("total", _b("+", _v("total"), _b("*", _v("i"), _n(k))))]),
            Print([_v("total")]),
        ]
    if kind == "count":
        m = r.randint(2, 4)
        return [
            Assign("evens", _n(0)),
            Assign("rest", _n(0)),
            For("n", r.randint(1, 4), r.randint(7, 9), 1, [
                If(Cmp("==", _b("%", _v("n"), _n(m)), _n(0)),
                   [Assign("evens", _b("+", _v("evens"), _n(1)))],
                   [Assign("rest", _b("+", _v("rest"), _v("n")))]),
            ]),
            Print([_v("evens"), _v("rest")]),
        ]
    if kind == "alt":
        return [
            Assign("x", _n(r.randint(1, 5))),
            For("i", 1, r.randint(5, 7), 1, [
                If(Cmp("<", _v("x"), _n(r.randint(8, 14))),
                   [Assign("x", _b("*", _v("x"), _n(2)))],
                   [Assign("x", _b("-", _v("x"), _v("i")))]),
            ]),
            Print([_v("x")]),
        ]
    return [
        Assign("a", _n(0)),
        Assign("b", _n(1)),
        For("i", 0, r.randint(5, 7), 1, [
            Assign("t", _b("+", _v("a"), _v("b"))),
            Assign("a", _v("b")),
            Assign("b", _v("t")),
        ]),
        Print([_v("a")]),
    ]


def _level3(r: random.Random):
    kind = r.choice(["digits", "collatz", "gcd", "countdown"])
    if kind == "digits":
        n = r.choice([r.randint(123, 987), r.randint(1000, 4999)])
        return [
            Assign("n", _n(n)),
            Assign("s", _n(0)),
            While(Cmp(">", _v("n"), _n(0)), [
                Assign("s", _b("+", _v("s"), _b("%", _v("n"), _n(10)))),
                Assign("n", _b("//", _v("n"), _n(10))),
            ]),
            Print([_v("s")]),
        ]
    if kind == "collatz":
        return [
            Assign("n", _n(r.choice([3, 5, 6, 7, 9, 10, 12]))),
            Assign("steps", _n(0)),
            While(Cmp(">", _v("n"), _n(1)), [
                If(Cmp("==", _b("%", _v("n"), _n(2)), _n(0)),
                   [Assign("n", _b("//", _v("n"), _n(2)))],
                   [Assign("n", _b("+", _b("*", _v("n"), _n(3)), _n(1)))]),
                Assign("steps", _b("+", _v("steps"), _n(1))),
            ]),
            Print([_v("steps")]),
        ]
    if kind == "gcd":
        a, b = r.choice([(48, 18), (36, 24), (84, 30), (45, 20), (56, 21), (90, 36), (70, 28)])
        return [
            Assign("a", _n(a)),
            Assign("b", _n(b)),
            While(Cmp("!=", _v("b"), _n(0)), [
                Assign("t", _b("%", _v("a"), _v("b"))),
                Assign("a", _v("b")),
                Assign("b", _v("t")),
            ]),
            Print([_v("a")]),
        ]
    start = r.randint(8, 14)
    d = r.randint(2, 3)
    return [
        Assign("n", _n(start)),
        Assign("log", _n(0)),
        While(Cmp(">", _v("n"), _n(0)), [
            Assign("log", _b("+", _b("*", _v("log"), _n(2)), _b("%", _v("n"), _n(2)))),
            Assign("n", _b("-", _v("n"), _n(d))),
        ]),
        Print([_v("log"), _v("n")]),
    ]


_LEVELS = {1: _level1, 2: _level2, 3: _level3}


def generate(seed: int, level: int):
    """Return (program, result) for ``seed`` at ``level``; retries until sized well."""
    r = random.Random(seed * 10 + level)
    for _ in range(200):
        prog = _LEVELS[level](r)
        try:
            res = run(prog, MAX_ROWS)
        except Exception:
            continue
        if MIN_ROWS <= len(res["rows"]) <= MAX_ROWS:
            return prog, res
    raise RuntimeError("could not generate a program of acceptable size")


def to_record(seed: int, level: int) -> dict:
    """Compact JSON-ready record. Rows store only the variables set at each step."""
    _, res = generate(seed, level)
    rows = []
    prev: dict = {}
    printed = 0
    for row in res["rows"]:
        changed = {k: v for k, v in row["vars"].items() if prev.get(k) != v or k not in prev}
        out = row["out"]
        rows.append([row["line"], changed, out[printed:] if len(out) > printed else ""])
        printed = len(out)
        prev = row["vars"]
    names = []
    for row in res["rows"]:
        for k in row["vars"]:
            if k not in names:
                names.append(k)
    return {"id": f"{level}-{seed}", "level": level, "code": res["lines"],
            "vars": names, "rows": rows, "output": res["output"]}
