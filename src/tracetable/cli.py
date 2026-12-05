"""Command line: print a program with its trace table, or export the web bank."""
from __future__ import annotations

import argparse
import json
import sys

from .generator import generate, to_record


def _table(res) -> str:
    names = []
    for row in res["rows"]:
        for k in row["vars"]:
            if k not in names:
                names.append(k)
    head = ["step", "line"] + names + ["output"]
    body = []
    prev_out = 0
    for i, row in enumerate(res["rows"], 1):
        printed = row["out"][prev_out:].rstrip("\n")
        prev_out = len(row["out"])
        body.append([str(i), str(row["line"])] + [str(row["vars"].get(n, "")) for n in names] + [printed])
    widths = [max(len(r[c]) for r in [head] + body) for c in range(len(head))]
    fmt = lambda r: " | ".join(x.ljust(w) for x, w in zip(r, widths)).rstrip()
    return "\n".join([fmt(head), "-+-".join("-" * w for w in widths)] + [fmt(r) for r in body])


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="tracetable", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="print one program, optionally with its answer")
    g.add_argument("--seed", type=int, default=1)
    g.add_argument("--level", type=int, choices=[1, 2, 3], default=1)
    g.add_argument("--answer", action="store_true", help="also print the trace table and output")
    e = sub.add_parser("export", help="write the program bank used by the web page as JSON")
    e.add_argument("--per-level", type=int, default=60)
    e.add_argument("--out", default="-")
    a = p.parse_args(argv)

    if a.cmd == "generate":
        _, res = generate(a.seed, a.level)
        for i, line in enumerate(res["lines"], 1):
            print(f"{i:>2}  {line}")
        if a.answer:
            print()
            print(_table(res))
            print("\noutput:\n" + res["output"], end="")
        return 0
    bank, seen = [], set()
    for level in (1, 2, 3):
        seed = 0
        while sum(1 for b in bank if b["level"] == level) < a.per_level:
            seed += 1
            rec = to_record(seed, level)
            key = "\n".join(rec["code"])
            if key in seen:
                continue
            seen.add(key)
            bank.append(rec)
    text = json.dumps(bank, separators=(",", ":"))
    if a.out == "-":
        sys.stdout.write(text)
    else:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {len(bank)} programs, {len(text)} bytes to {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
