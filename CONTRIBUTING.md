# Contributing

Thank you for helping. Small, focused changes are easiest to accept.

## A box was wrong

That is the most useful report. Open an issue with:

- what you asked, in your words
- what the box said, and what is true
- the proof line of that box, from `_Cerebro/ABC proof/ABC-05.md`

Leave out anything private. This repository is public.

## Change something

1. Fork the repository and make a branch.
2. Make the change. The skill is in `skills/cerebro`.
3. Run the tests. You need Python 3.11 or newer and Git, and a browser for the picture tests:

   ```bash
   python -X utf8 tests/run.py
   ```
4. Open a pull request that says what was wrong before and what is better now.

If you changed the instructions (`SKILL.md`, `modes`, `style.md`), also try them with a fresh Claude session. The steps are at the top of `tests/behaviour.py`. It makes a small shop with traps in it and grades the diagram.

## House rules

- **No packages.** The scripts use only what comes with Python, so installing stays one command.
- **The look stays.** Hand-drawn, one colour with one meaning. Better helpers are welcome, a new style is not.
- **A new mode needs a question** that no other mode answers. Most ideas fit inside one. Add it to `SKILL.md`, `share.py`, the README, `scenarios.md`, the map, the quiz in `tests/behaviour.py` and the number in `docs/art/hero.svg`. `tests/test_names.py` compares them.
- **A rule that matters is checked by a script,** not only asked for in words.
- **Short words.** Many readers don't have English as their first language.
- **Say where an idea came from** in `skills/cerebro/CREDITS.md`, with its licence.

| Where | What |
|---|---|
| `SKILL.md` | The steps every mode shares |
| `modes/` | One file per mode. Only the one in use is read |
| `reference/` | Numbers, weak points, common systems, requests and their mode, the first run |
| `scripts/` | Diagram numbers, proof checks, code facts, ways in, saving, sharing |
| `kit/` | The drawing library, the layout checker and the preview |
