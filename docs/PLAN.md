# Prototype 0 plan

Status: Android TV slice is in progress. On 2026-12-17 the real driver for prototype 0 was set to Android TV. The second family is deferred. The runnable bench is `python3 -m orbit.bench`.

Checked against `PROJECT_BRIEF.md` sections 8, 9, 13, and 14 on 2026-12-17. Section 0 of the brief is still blank, so the second real driver is a decision rule, not a locked choice. See the questions at the bottom.

## What this plan builds

One Android app (the hub), one optional Python tray agent on the PC, and fake TV servers so the tests run without a television.

The app turns English, Hindi, and Hinglish text into one canonical command, checks it with a policy engine, and sends it through whichever transport the paired TV actually supports. Brand names stay inside drivers and data files.

Prototype 0 proves the abstraction: the same `tv.volume_set` works on two different protocol families, a third driver can be added without touching the pipeline, and the UI tells the truth about what each TV can do.

It does not include voice, an LLM, a backend, billing, remote access outside the home, iOS, or "play this episode".

## Stack

| Piece | Choice | Why |
|---|---|---|
| Phone hub | Kotlin, Jetpack Compose, minSdk 26, targetSdk 36 | The brief requires an Android hub. Play requires target API 36 for new apps as of 31 Aug 2026. |
| Shared logic | Plain Kotlin JVM module `:core` | Normalizer, router, policy, fingerprinter, resolver, and driver codecs must have unit tests with no device and no emulator. |
| Phone shell | `:android` app module | UI, foreground service, NSD/SSDP, Keystore. It calls `:core`. It does not contain brand `if` statements. |
| PC agent | Python 3.11+, stdlib `ssl` + a small tray library | The brief specifies Python for the prototype. Three allowlisted actions only. |
| Fakes and CI | Python fake servers in `fakes/`, plus JVM tests | CI has no television. Recorded discovery fixtures live next to the tests. |
| Data | JSON in `data/`, schema-checked | App IDs, key codes, and fingerprints are data. Unverified entries are never used silently. |

Details and rejected options are in `docs/DECISIONS.md`.

## Scaffold (after approval, milestone M0)

```
PROJECT_BRIEF.md
README.md
docs/           PLAN, DECISIONS, TV_DRIVERS, then PROTOCOL, COMPATIBILITY, RELIABILITY
android/        Compose app, service, NSD, Keystore. Depends on :core
core/           JVM: pipeline, policy, registry, tv abstraction, driver interface
data/           app_catalog.json, keymap.json, fingerprints.json
fakes/          one scriptable server per driver, including auth prompts and drops
pc-agent/       tray, QR pairing, three tools
protocol/       JSON Schema for the phone↔PC messages, plus fixtures
tools/          conformance runner and the reliability harness
.github/workflows/
```

`:core` is the one deliberate difference from the tree in section 6 of the brief. The packages the brief names (`pipeline/`, `policy/`, `tv/core/`, `tv/drivers/`) live inside `:core` with those names. The Android module only hosts what needs Android APIs. A new driver still may touch only `core/tv/drivers/<name>/`, `data/`, `fakes/`, and `docs/TV_DRIVERS.md`.

## Milestones

Each milestone ends with tests run, a short note of what is still unverified, and a stop. The next milestone does not start until you say so.

### M0 — Scaffold, fake driver, pipeline, policy

Deliverables

- Gradle build for `:core` and `:android`. Compose shell with four screens that can run on a fake device: Add a TV, remote, command box, audit log.
- `fake` driver and an in-process fake session: scripted latency, one dropped command, and a pairing prompt the UI must answer.
- Normalizer and rules router for the canonical tools in section 7.1, with English, Hindi, and Hinglish aliases for volume, mute, home, back, directions, select, power, and "open YouTube".
- Policy engine: SAFE executes, CONFIRM shows one dialog, BLOCKED never executes. Audit row for every decision, args redacted, no tokens in the log.
- Empty-but-valid `data/*.json` and a loader that rejects a file that fails the schema.

Tests

- Table-driven router cases, including "TV ka volume 20 karo", "mute the tv", and the negative "delete all files on my laptop".
- Policy: `pc.lock` is CONFIRM; a BLOCKED tool has no executor; redaction test fails if a fixture secret appears in the log.
- Fake driver conformance pack: pair, connect, declared capabilities match a scripted probe, one injected failure returns `Failure` and does not throw.

Advances B2 (one command, one driver so far), B5 (fake TV shows tier A and an honest capability list), B8.

Does not claim B1 yet. One family is not enough.

### M1 — Discovery and fingerprinting

Deliverables

- `DiscoverySignals` and a fingerprinter that ranks drivers from mDNS service types, SSDP notification targets, and a fetched device-description document.
- `data/fingerprints.json` seeded only with signals cited in `docs/TV_DRIVERS.md`. Each row has a source and a confidence. Rows we have not observed are marked `observed: false` and cannot win a match by themselves.
- Logical device graph: identity is a stable id (UUID, serial, or MAC when the description provides one), never the IP. Two transports at the same identity collapse into one TV.
- Wizard path when nothing matches: pick a family, run the likely driver, ask "did the volume change?", otherwise stop. No subnet scan and no credential guessing.
- Manual IP entry for the case where the router blocks multicast. The screen explains client isolation in plain language.

Tests

- Fixture signals for Android TV remote-service mDNS and for an LG webOS SSDP response resolve to two different platforms without a brand question (B1 on fixtures).
- An IP-only change keeps the same logical device (B6, identity half).
- A description that embeds instruction-like text is stored as data and cannot change policy.

Advances B1 (fixtures), B6 (identity). Live LAN discovery on your Wi-Fi stays unverified until you run it.

### M2 — Android / Google TV driver

Blocked on your approval of the reverse-engineered command channel. See `docs/TV_DRIVERS.md`. If you say no, this milestone becomes "emulator spike only" and we do not ship the driver.

Deliverables

- `androidtv_remote` driver: pair (on-screen code), connect with the paired client certificate, capabilities from what the session actually answers, invoke for the canonical tools the conformance pack verified.
- Fake server in `fakes/androidtv/` that speaks the pairing prompt, accepts the code, then drops, delays, and reports power and volume.
- A note in `docs/TV_DRIVERS.md` of an Android TV emulator boot: does `_androidtvremote2._tcp` appear, and do 6466/6467 answer? A third-party write-up says the API 34 image does. That is unverified here. If the image does not, the driver is "fake-server verified" and the emulator line in `docs/COMPATIBILITY.md` says so.

Tests

- Conformance pack against the fake server (B3).
- `tv.volume_set 20` uses the same tool object as the fake driver (B2).
- Reconnect after a dropped socket. The 15-second budget is measured against the fake server's scripted drop, and separately against the emulator if the service exists (B6, network half).

Does not claim a pass on a real Xiaomi, TCL, Sony, or Realme set.

### M3 — Second protocol family (the abstraction test)

The driver is chosen by your test devices, in this order:

1. The family you can actually put on Wi-Fi, if it is Fire TV, Samsung Tizen, or LG webOS.
2. If you have none of those, `lg_webos` against a fake SSAP server. It is a different protocol from Android TV (JSON over a WebSocket, on-screen Allow, client key). It will be labeled unverified on hardware.

Fire TV via ADB is not the default. It is a developer shell, it asks you to leave debugging on, and current Vega OS sticks do not speak ADB. It is built in M3 only if a Fire OS device is the one you can test, and only after you accept that risk in writing.

The implementation may change only `core/tv/drivers/<name>/`, `data/`, `fakes/`, and `docs/TV_DRIVERS.md`. If the pipeline, router, policy, UI, or resolver needs a brand-specific edit, stop and explain. That failure is a useful result. Do not "just fix" the core inside this milestone.

Tests

- Same conformance pack as M2, against this driver's fake server (B3, B4).
- Fingerprinter fixture for this family plus the Android TV fixture, still with no brand question (B1).
- `tv.volume_set 20` executes on both drivers with no change to the tool (B2).
- A capability the fake reports as unsupported comes back as an honest unsupported result, not a silent success (harness item 14).

### M4 — PC agent and phone pairing

Deliverables

- `docs/PROTOCOL.md`: JSON-RPC 2.0 over TLS, the three methods, the error codes in section 7.7.
- PC tray process. Listens only on a private LAN address. QR payload `{v, hosts, port, cert_sha256, token, name}` with a 120-second one-time token. Phone pins the certificate fingerprint. Later sessions use the pinned cert and a signed challenge.
- Exactly three tools: `pc.open_app` (allowlist in a config file you can edit), `pc.lock` (CONFIRM on the phone; the PC cannot approve itself), `pc.screenshot`.
- Secrets in the OS keychain, or in a file encrypted with a key in that keychain. Nothing in the repo and nothing in logs.
- Autostart for the OS you name in Section 0. The other operating systems get the interface and a documented "not built" line, not a fake implementation.

Tests

- Protocol fixtures: bad token, expired token, non-private bind address refused, unknown method is `-32002` or an application error and does not run a shell.
- `pc.lock` without a phone confirm does not lock (B8).
- A unit test that the screenshot bytes are not written into the audit message.
- QR pairing timed on the machine where the agent runs. The report states the OS. B9's "under 30 seconds" and idle CPU are measurements, not claims, until that run exists. Linux can be measured in CI; Windows and macOS wait for your machine.

### M5 — Conformance harness, matrix, hardening

Deliverables

- `tools/` runs the shared pack against every fake server and writes `docs/COMPATIBILITY.md` and `docs/RELIABILITY.md`.
- The 14-line starter suite from section 17, against fakes, repeated enough times to compute success rate and p50/p95. Real-device rows stay empty until you run them.
- Circuit breaker covered by a test: after repeated failures the resolver stops using that transport and says so.
- APK size recorded. The target is under 30 MB. If Compose pushes it over, we cut assets before we cut the architecture.
- In-app page for OEM battery restrictions. It does not pretend to detect every Xiaomi, Oppo, Vivo, or Realme killer.

B7 (95% of 50 runs on each real TV you own) is reported PASS only with a log from that device. With no real TV it is UNVERIFIED, not PASS.

## Acceptance map

| Criterion | Where it is earned | Honest gap until you have hardware |
|---|---|---|
| B1 two families, no brand question | M1 fixtures, M3 live fakes | A real second brand |
| B2 same command, two drivers | M3 | — |
| B3 conformance | M0 fake, M2, M3 | Real-device column |
| B4 new driver, allowed folders only | M3, by construction | — |
| B5 honest tier | M0 onward | — |
| B6 pair < 60s, reconnect < 15s, IP change | M1 identity; M2 reconnect on fake and emulator | Your Wi-Fi and your TV |
| B7 95% / 50 runs | M5, real devices only | Your TVs |
| B8 confirm, block, audit, no secrets | M0 and M4 | — |
| B9 QR < 30s, idle CPU | M4 measurement | Your PC OS if it is not Linux |

## What I will not do inside a milestone

- Control your real TV or PC without telling you the exact command and waiting for your OK.
- Scan a subnet, brute-force a PIN, or bypass an on-screen pairing prompt.
- Mark a catalog entry `verified: true` without a device name and a date.
- Start P1 (Samsung/LG/IR beyond the one second driver, LLM, voice).

## Stop

Waiting for "approved", or for edits to this plan. The five questions are in the review message and repeated here so the plan stands alone.

1. Which TVs or sticks can you put on the same Wi-Fi? Brand, model, OS, year. "None" is a valid answer.
2. What OS is the PC the tray agent must start on, and can that PC run an Android TV emulator?
3. What phone will install the app (model and Android version), and does it have an IR blaster? "Unknown" is fine.
4. Which of these may prototype 0 depend on: the Android TV Remote v2 command channel, LG webOS SSAP, the Samsung remote WebSocket, Fire TV ADB? Roku ECP is recommended out.
5. Which streaming apps should the first catalog know (YouTube plus one more), and should the GitHub repo `orbit` be public or private?
