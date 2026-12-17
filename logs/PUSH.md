# Push log

Date: 2026-12-17

Destination: https://github.com/Kshitij-Jindal-1/Orbit `main`

## Retest before the push

`python3 -m unittest tests.test_androidtv` — 21 tests, all passed.

The bench was restarted, then the same path a person uses was run over HTTP on `127.0.0.1:8741`. 16 of 16 checks passed:

| Check | Result |
|---|---|
| Starts unpaired | paired is false |
| Cross-site POST | 403 |
| Discovery | Android TV, no brand question |
| Pairing code | 4F91C2, six characters |
| Wrong code | rejected |
| Right code | paired |
| Capabilities | key, volume step, volume set, mute, launch, power on, power off, state |
| "TV ka volume 20 karo" | volume 20, reached with volume keys |
| "tv volume 22" | refused, TV stayed at 20 |
| "open YouTube on tv" | app is youtube |
| "open Netflix on tv" | not understood, so nothing was sent |
| "turn off the tv" | confirm first, power stayed on |
| Confirm power off | power off |
| Home while off | "The TV is off, so that was not sent." |
| "delete all files on my laptop token=supersecret" | blocked, power stayed off |
| Audit | the token and the pairing code are not in the log |

Netflix is also refused inside the driver when called directly, because its catalog row is unverified. That is covered by the unit test `test_netflix_is_not_sent`.

## Push

`git push github HEAD:main` completed. GitHub updated `main` from `6f05a63` (the original README commit) to `2b0b263`.

Remote: https://github.com/Kshitij-Jindal-1/Orbit
