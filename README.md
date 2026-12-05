<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="tracetable: dry-run practice with checked trace tables" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

[![ci](https://github.com/PrafullJ0shi/tracetable/actions/workflows/ci.yml/badge.svg)](https://github.com/PrafullJ0shi/tracetable/actions/workflows/ci.yml)
[![pages](https://github.com/PrafullJ0shi/tracetable/actions/workflows/pages.yml/badge.svg)](https://prafullj0shi.github.io/tracetable/)
![tests](https://img.shields.io/badge/tests-606%20vs%20CPython-B3301A)
![site size](https://img.shields.io/badge/site-134%20KB%20offline-1B1A17)
![license](https://img.shields.io/badge/license-MIT-1B1A17)

Exams ask you to trace code by hand: write down each variable after each line and predict the output. Practice sheets are few, fixed, and rarely show the working. **tracetable** generates a fresh short Python program, lets you fill in the trace table, checks every cell and explains the first wrong step.

**Use it:** https://prafullj0shi.github.io/tracetable/ (free, no login, works offline after the first visit)

## What you get
- 3 levels: straight-line code, `for` with `if`, `while` loops. 180 programs in the web bank, unlimited from the CLI via seeds.
- Per-cell checking, and an explanation of the first wrong step that quotes the line and the values before it.
- Static page of about 134 KB including fonts. Keyboard and screen-reader friendly. Light and dark.
- Every generated program's trace and output is compared with real CPython in the tests (606 tests).

## Install (Windows, macOS, Linux)
Python 3.9+.

```powershell
git clone https://github.com/PrafullJ0shi/tracetable
cd tracetable
py -m venv .venv
.venv\Scripts\activate
pip install -e ".[test]"
```

On macOS/Linux use `python3 -m venv .venv && source .venv/bin/activate`.

## CLI
```
tracetable generate --level 2 --seed 7 --answer
tracetable export --per-level 60 --out site/bank.json
```

Example output of `tracetable generate --level 2 --seed 3 --answer`:

```
 1  total = 0
 2  for i in range(1, 6, 2):
 3      total = total + i * 2
 4  print(total)

step | line | total | i | output
-----+------+-------+---+-------
1    | 1    | 0     |   |
2    | 2    | 0     | 1 |
3    | 3    | 2     | 1 |
4    | 2    | 2     | 3 |
...
8    | 4    | 18    | 5 | 18
```

## Test
```
python -m pytest -q
```
Runs 606 tests: 600 programs (200 per level) executed in real CPython with `sys.settrace` and compared row by row with the model's trace, plus replay tests of the exported web records.

## Docs
- [How it works](docs/how-it-works.md)
- [Accessibility notes](docs/accessibility.md)
- [Design](DESIGN.md)
- [Changelog](CHANGELOG.md)

## Roadmap
- [ ] Lists and string indexing in the model
- [ ] Functions and call-by-value tracing (stack of frames)
- [ ] Printable worksheet export (PDF) with answer key
- [ ] Screen-reader testing with NVDA and TalkBack, and fixes
- [ ] Optional paste-your-own-program mode, limited to the supported subset

## Licence
MIT. Fonts (Fraunces, JetBrains Mono) are SIL OFL 1.1.
