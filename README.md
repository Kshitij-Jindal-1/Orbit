# Orbit

An Android app that controls a TV, a PC, and the phone itself from one place on the home Wi-Fi. The user does not name the TV brand. The phone discovers the set, fingerprints it, and picks a driver.

Prototype 0, so far, is an Android TV bench. You type a command, a rules router turns it into one canonical tool, and a driver sends it to a fake Google TV. Pairing uses the on-screen code. A real television has not been used. Samsung, LG, and Fire TV are not in this build.

```bash
python3 -m unittest tests.test_androidtv
python3 -m orbit.bench
```

The bench listens on `127.0.0.1:8741`.

The plan and the protocol research are still the source of truth for what comes next.

Read these first:

- `PROJECT_BRIEF.md` — product, contracts, prototype-0 scope, acceptance criteria B1–B9
- `docs/PLAN.md` — milestones, what each one tests, and what is blocked on your answers
- `docs/DECISIONS.md` — stack and the choices that are already settled
- `docs/TV_DRIVERS.md` — per-family protocol notes, with sources checked on 2026-12-17
- `docs/COMPETITORS.md` — what already covers a TV, a PC, or both, and the sentence none of them ship
- `logs/MIGRATION.md` — how this tree landed in the GitHub repository
- `logs/PUSH.md` — the retest that ran before the push

Prototype 0 is local-only. There is no account, no cloud model, and no billing in this phase.
