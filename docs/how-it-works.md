# How it works

## Row rule
A trace table has one row per executed step:
- every executed assignment or `print` call is one row;
- a `for` header is one row each time it sets the loop variable (the final check that ends the loop is not a row);
- `if`, `else` and `while` lines are not rows, because they assign nothing.

Each row records the line number, the value of every variable *after* the step, and any text printed by that step.

## Why the trace can be trusted
`tracetable.model` has its own small interpreter (integers, `+ - * // %`, comparisons, `for range`, `while`, `if/else`, `print`). The generator builds programs from that model and the interpreter produces the expected trace.

`tests/cpython_trace.py` then executes the rendered source text in real CPython with `sys.settrace`, takes the variable state at the next line event after each row line, and compares line numbers, variables and printed output step by step. If the model and CPython ever disagree, the test fails. Mutating the interpreter (for example making `%` off by one) makes 360 of the 606 tests fail.

## Generated levels
1. Straight-line assignments with `+ - * // %`.
2. `for` loops with `if/else`: sums, counting, alternating rule, Fibonacci.
3. `while` loops: digit sum, Collatz step count, Euclid's gcd, a countdown that builds a number.

Programs are limited to 4-16 rows so a table fits one screen.

## The web page
`tracetable export` writes `site/bank.json`: 60 programs per level (180, 57,536 bytes). Rows store only the variables that changed, and the page rebuilds the full state. Whole site size is about 134 KB including fonts. A service worker caches everything on first load.

Checking compares each cell, trimmed, with the expected string. The first wrong cell in reading order gets an explanation that quotes the line, the variable values before the step and the correct result.
