# Contributing to PulseDeck

Thanks for helping. The short version:

1. Fork the repo and create a branch.
2. Set up: `python -m venv .venv`, activate it, then `pip install -e .[dev]`.
3. Make your change and run `pytest`. CI runs the same tests on Ubuntu and Windows.
4. Open a pull request that explains what changed and why.

Good first contributions: a new theme (one line in `pulsedeck/themes.py`), a translation fix in the README files, a new well-known port label in `pulsedeck/metrics.py`, or a bug report with your OS, Python version and terminal.

Please keep PulseDeck local-first: no telemetry, no hard-coded keys, no outbound calls the user did not configure.
