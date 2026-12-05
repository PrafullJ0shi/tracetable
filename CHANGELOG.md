# Changelog

## 0.1.0 - 2026-12-05
- Program model with an independent interpreter that produces the expected trace.
- Seeded generator with three levels (straight-line, for/if, while).
- CLI: `tracetable generate` and `tracetable export`.
- Static web page: fill-in trace table, per-cell checking, first-wrong-step explanation.
- Offline support through a service worker; no login, no network after first load.
- Test suite comparing every generated program's trace and output with real CPython.
