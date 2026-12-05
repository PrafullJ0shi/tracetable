import json

import pytest

from tracetable.generator import generate, to_record
from tracetable.model import run
from cpython_trace import cpython_rows

CASES = [(lvl, seed) for lvl in (1, 2, 3) for seed in range(1, 201)]


@pytest.mark.parametrize("level,seed", CASES)
def test_model_trace_equals_cpython_trace(level, seed):
    _, res = generate(seed, level)
    src = "\n".join(res["lines"]) + "\n"
    rows, out = cpython_rows(src)
    assert out == res["output"]
    assert len(rows) == len(res["rows"]), src
    for step, (mine, real) in enumerate(zip(res["rows"], rows), 1):
        assert mine["line"] == real["line"], (step, src)
        assert mine["vars"] == real["vars"], (step, src)
        assert mine["out"] == real["out"], (step, src)


@pytest.mark.parametrize("level", [1, 2, 3])
def test_records_replay_to_cpython_values(level):
    """The compact web record, replayed, must reproduce CPython's variables and output."""
    for seed in range(1, 61):
        rec = to_record(seed, level)
        src = "\n".join(rec["code"]) + "\n"
        rows, out = cpython_rows(src)
        env, printed = {}, ""
        assert len(rec["rows"]) == len(rows)
        for (line, changed, text), real in zip(rec["rows"], rows):
            env.update(changed)
            printed += text
            assert line == real["line"]
            assert env == real["vars"]
            assert printed == real["out"]
        assert printed == out == rec["output"]


def test_cpython_helper_detects_a_wrong_model():
    prog_src = "x = 1\nx = x + 1\nprint(x)\n"
    rows, out = cpython_rows(prog_src)
    assert [r["vars"].get("x") for r in rows] == [1, 2, 2]
    assert out == "2\n"


def test_generation_is_deterministic_and_bounded():
    for level in (1, 2, 3):
        a = generate(7, level)[1]
        b = generate(7, level)[1]
        assert a == b
        assert 4 <= len(a["rows"]) <= 16


def test_bank_json_is_valid():
    from tracetable.cli import main
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main(["export", "--per-level", "5"])
    bank = json.loads(buf.getvalue())
    assert len(bank) == 15
