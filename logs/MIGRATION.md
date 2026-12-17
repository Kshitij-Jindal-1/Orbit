# Migration log

Date: 2026-12-17

## From

The prototype was built in this session's working branch, `cursor/orbit-plan-3180`, before a GitHub repository existed.

## To

https://github.com/Kshitij-Jindal-1/Orbit

The repository already had one commit. Its only file was `README.md`, whose entire contents were:

```
# Orbit
```

That heading is kept. The README now also says how to run the bench.

## What moved

- `orbit/` command pipeline, policy, audit log, and the Android TV driver
- `bench/` the page that drives the fake Google TV
- `data/` keymap, app catalog, fingerprints
- `tests/test_androidtv.py`
- `docs/` plan, decisions, protocol notes, competitor search
- `PROJECT_BRIEF.md`

## What did not move

- A phone APK. This machine has no Android SDK, so prototype 0 is the Python bench.
- Samsung, LG, and Fire TV drivers.
- Any result from a physical television. The set in the bench is in-process.

## History

The GitHub repository and this branch did not share a parent commit. The push brings the branch onto `main` and keeps the original README commit in the history.
