"""Run source in real CPython and collect a trace in the tracetable row format."""
import ast
import io
import sys
from contextlib import redirect_stdout


def cpython_rows(source: str):
    tree = ast.parse(source)
    row_lines, for_spans = set(), {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.Expr)):
            row_lines.add(node.lineno)
        elif isinstance(node, ast.For):
            row_lines.add(node.lineno)
            for_spans[node.lineno] = node.end_lineno
    events = []  # (lineno, locals copy, stdout length) taken at each line/return event
    buf = io.StringIO()

    def local(frame, event, arg):
        if event in ("line", "return"):
            env = {k: v for k, v in frame.f_globals.items() if not k.startswith("__")}
            events.append((frame.f_lineno if event == "line" else None, env, len(buf.getvalue())))
        return local

    def glob(frame, event, arg):
        if event == "call" and frame.f_code.co_filename == "<trace>":
            return local
        return None

    code = compile(source, "<trace>", "exec")
    ns = {"__name__": "traced"}
    old = sys.gettrace()
    with redirect_stdout(buf):
        sys.settrace(glob)
        try:
            exec(code, ns)
        finally:
            sys.settrace(old)
    text = buf.getvalue()
    rows = []
    for i, (ln, _env, _o) in enumerate(events[:-1]):
        if ln not in row_lines:
            continue
        nxt_ln, nxt_env, nxt_out = events[i + 1]
        if ln in for_spans and (nxt_ln is None or nxt_ln > for_spans[ln]):
            continue  # loop exhausted: header ran but assigned nothing
        rows.append({"line": ln, "vars": nxt_env, "out": text[:nxt_out]})
    return rows, text
