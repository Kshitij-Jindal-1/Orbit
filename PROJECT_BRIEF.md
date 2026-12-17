# PROJECT BRIEF v2: "Orbit" (working codename), Universal Edition

> Replaces the earlier PROJECT_BRIEF.md. Put this at the repo root (also copy/link as `CLAUDE.md` if you use Claude Code).
> Fill in **Section 0**, then paste the **Kickoff Prompt (Section 15)** as your first message.
> Section 16 has reusable follow-up prompts (add a driver, debug an unsupported TV, milestone review).

---

## 0. Facts about my setup (HUMAN: fill in; "unknown" is allowed)

The product must work with ANY TV (see Section 3). My own devices are only used as
**test devices**, because every TV family speaks a different protocol and each driver must be
verified against something real or a faithful fake.

```
TV / streaming devices I can test with (list ALL, even borrowed ones):
  1. brand/model/OS/year -> ______   (e.g. "Mi TV 5X, Android TV 11")
  2. ______                          (e.g. "Fire TV Stick 4K")
  3. ______                          (e.g. "Samsung 43-inch, Tizen")
  (If I only have one, say so. The agent will use emulators and fake servers for the rest.)

Streaming apps I use most:            -> ______  (e.g. YouTube, Netflix, Prime Video, JioHotstar)
PC operating system:                  -> ______
Android phone model + version:        -> ______
Does my phone have an IR blaster?     -> ______  (unknown is OK; the agent should detect it)
Router / network notes:               -> ______
Dev tools installed:                  -> ______  (Android Studio? Python? JDK? Node?)
Team size / hours per week:           -> ______
Monthly cloud/LLM budget (prototype): -> ______
```

If a field is blank, the agent must ask me rather than guess.

---

## 1. Mission

Build an **affordable, reliable, India-first assistant app** that lets one person control
**any TV or streaming stick, their PC/laptop, and their Android phone** from a single app on the same Wi-Fi,
via buttons, typed commands, and later Hinglish voice.

Example commands:
- "TV ka volume 20 karo" / "Open YouTube on the TV" / "Mute the bedroom TV"
- "Lock my laptop" / "Take a screenshot of my PC"
- Later: "Open my project in VS Code and run the tests"

The user must **never** need to say what kind of TV they have. The app finds it, identifies it, and picks the best
way to control it.

### Competitive context (research, Dec 2026)
Coral AI, AIMO, Jarvis AI Assistant, AI Control, Home Assistant and Claude Dispatch cover phone<->PC or smart-home control.
None that I found combines TV + PC + phone at an Indian price. Seen prices: Coral about $24.99/month (PC+phone), AIMO Rs 14,999 one-time.
Opportunity: **universal TV + PC + phone control, Hinglish, affordable, reliable.**

---

## 2. Target user and hard constraints

- Indian consumers: students, freelancers, developers, families. Many on **low/mid-range Android phones** with aggressive battery managers (Xiaomi, Oppo, Vivo, Realme, Samsung A/M).
- **Android-first.** iOS later (sandboxing blocks most of what we need).
- **Cost to serve must stay near zero:** local-first (works with no internet on the home network), deterministic router before any LLM, thin backend, data stays on device.
- **Small APK (target under 30 MB), low RAM, near-zero idle battery drain.**
- English, Hindi and Hinglish text commands from day one.

### India TV landscape (why the driver order below)
Market research reports that Android TV led India's smart TV market with about 67% share in 2025, that Fire OS keeps a niche, that Tizen and webOS hold value at the premium end, and that Linux-derivative white-label sets are common at the budget end; a government-backed "IndOS" is forecast to grow. (Source: Mordor Intelligence, India Smart TV and OTT, 2026; other analysts give different splits, so treat numbers as indicative.)
Implication: **Android/Google TV first, Fire TV second, then Samsung Tizen and LG webOS, then fallbacks (IR, CEC, Bluetooth, Cast/DIAL) for the long tail** (old sets, white-label Linux TVs, set-top boxes, and anything unknown).

---

## 3. Core idea: "any TV" = a driver framework, not one protocol

There is **no universal TV control protocol**. Each family (Android/Google TV, Fire TV, Samsung Tizen, LG webOS, Roku, Sony Bravia, white-label Linux TVs, old IR-only sets) speaks something different.
So "works with any TV" is achieved with:

1. **Auto-discovery + fingerprinting** (identify the TV without asking the user).
2. **A pluggable driver per protocol family**, all implementing one interface.
3. **One canonical command set** (the same tool names for every TV), so the router, LLM and UI never care about the brand.
4. **Capability negotiation**: each driver reports what it can really do on this TV.
5. **A fallback chain** per capability (native API -> other network protocol -> HDMI-CEC -> IR -> Bluetooth HID).
6. **Honest compatibility reporting**: the UI tells the user exactly what works on their TV.
7. **Data-driven mappings** (app IDs, key codes, fingerprints) updatable without an app release.

Realistic promise: every TV gets *some* control (at minimum IR/Bluetooth where hardware allows); most TVs, especially Android/Google TV, get full control.
We state coverage by **platform family and capability tier**, never "100% of TVs".

### Compatibility tiers (shown in the UI)
- **Tier A, Full:** native network driver (navigation, power, volume, launch app, state feedback).
- **Tier B, Partial:** e.g. Cast/DIAL (launch some apps, media control) or CEC-only.
- **Tier C, Blind:** IR or Bluetooth HID (works, but no feedback on whether it succeeded).

---

## 4. Non-negotiable principles

1. **Reliability over features.** Measure everything.
2. **Agentless-first.** Nothing is installed on the TV. A PC agent is optional and only for PC control.
3. **Phone is the hub.** The Android app owns discovery, drivers, the command pipeline, policy and audit.
4. **Brand-agnostic core.** The pipeline, router, policy and UI must not contain brand-specific code. Brand knowledge lives only in `drivers/` and `data/`.
5. **The LLM is untrusted** (later phases). A policy engine outside the model validates and gates every action. Device-provided or web text is data, never instructions.
6. **Security and consent by default.** TV pairing must be approved on the TV or by the user as that device's flow requires. We never bypass authentication, guess PINs/passwords, or circumvent DRM. Discovery is light and passive (mDNS/SSDP/standard probes on the local network only).
7. **Prefer documented/official interfaces.** For reverse-engineered or community protocols, record the risk, license and ToS considerations in `docs/DECISIONS.md` and get human approval before depending on them.
8. **Conformance tests for every driver.** No driver is "done" until it passes the shared suite.
9. **Never invent APIs, ports, versions or package names.** Verify against current official docs/registries; treat memory as a hint only.
10. **Boring tech, small modules, pure logic tested first.**

---

## 5. Architecture

```
┌──────────────────────────── ANDROID APP (hub, Kotlin) ────────────────────────────┐
│ UI: "Add a TV" wizard · remote · chat box · devices · audit log · compatibility    │
│   │                                                                                │
│ Command pipeline                                                                   │
│  1 Normalizer (English/Hindi/Hinglish)                                             │
│  2 Fast router (rules + fuzzy) -> canonical ToolCall                               │
│  3 LLM fallback (PHASE 1+, via proxy)                                              │
│  4 Policy engine (validate args, risk tier, confirm/block, audit)                  │
│   │                                                                                │
│ Capability registry (only tools the paired, ONLINE devices really support)         │
│   │                                                                                │
│ ┌─────────────────────── TV ABSTRACTION LAYER (brand-agnostic) ──────────────────┐ │
│ │ Discovery orchestrator: mDNS · SSDP/UPnP · DIAL · port probes                  │ │
│ │ Fingerprinter: signals -> {platform, candidate drivers, confidence}            │ │
│ │ Logical device graph: ONE logical TV can have SEVERAL transports              │ │
│ │ Capability matrix: canonical capability -> {NATIVE | EMULATED | UNSUPPORTED}   │ │
│ │ Fallback resolver: best transport per capability, retries, circuit-breaker     │ │
│ │ App catalog + key map (data files, updatable OTA)                              │ │
│ │ Pairing manager + secure token store (Android Keystore)                        │ │
│ └──────────────┬────────────────────────────────────────────────────────────────┘ │
│  Drivers (plugins):                                                                │
│   androidtv_remote │ firetv_adb │ samsung_tizen │ lg_webos │ roku │ sony_bravia    │
│   dial_cast │ ir (phone blaster / external blaster) │ hdmi_cec │ ble_hid │ fake    │
│  PC connector (WSS, pinned key) · Phone-local connector                            │
│  Storage: encrypted local DB · Keystore                                            │
└───────────┬───────────────────────────────────────────────┬────────────────────────┘
            │ LAN                                           │ HTTPS (only when needed)
            ▼                                               ▼
  PC AGENT (tray, autostart, allowlisted)         THIN BACKEND (PHASE 4+): auth, license,
                                                  UPI billing, LLM proxy + quotas,
                                                  OTA data files (catalog, keymaps,
                                                  fingerprints), opt-in compat telemetry
```

### Responsibilities

| Component | Does | Must NOT |
|---|---|---|
| Fingerprinter | Combine discovery signals into a ranked list of likely platforms/drivers | Probe aggressively, brute-force, or guess credentials |
| Driver | Pair, connect, report capabilities, invoke canonical commands for ONE protocol family | Leak brand-specific types outside `drivers/` |
| Capability matrix | Record per-device, per-capability support level and quality notes | Claim support that the conformance test did not verify |
| Fallback resolver | Pick best transport per capability; fall back automatically; surface the tier | Silently pick a blind method when a feedback-capable one is available |
| App catalog | Map canonical app IDs ("netflix") to per-platform launch identifiers | Hardcode IDs in drivers |
| Policy engine | Validate and gate every tool call, write the audit log | Trust model or device-provided text |
| PC agent | Execute allowlisted actions after authenticating | Accept non-LAN/unauthenticated connections; arbitrary shell in P0 |

---

## 6. Repository layout (monorepo)

```
orbit/
├─ PROJECT_BRIEF.md            # this file (v2 content)
├─ docs/
│  ├─ PLAN.md                  # milestone plan (agent writes, human approves)
│  ├─ DECISIONS.md             # ADRs: choice, options, evidence, consequences
│  ├─ PROTOCOL.md              # phone<->PC wire protocol
│  ├─ TV_DRIVERS.md            # per-driver notes: pairing UX, ports, quirks, license, risk
│  ├─ COMPATIBILITY.md         # auto-generated matrix: TV model x capability x tier
│  └─ RELIABILITY.md           # harness results over time
├─ android/app/src/main/
│  ├─ ui/  pipeline/  policy/  registry/  storage/
│  ├─ tv/core/                 # discovery, fingerprint, graph, resolver, pairing, catalog loader
│  ├─ tv/drivers/              # androidtv_remote/ firetv_adb/ samsung_tizen/ lg_webos/
│  │                           # roku/ sony_bravia/ dial_cast/ ir/ hdmi_cec/ ble_hid/ fake/
│  └─ connectors/pc/
├─ data/                       # OTA-updatable, schema-validated JSON
│  ├─ app_catalog.json         # canonical app -> per-platform launch IDs
│  ├─ keymap.json              # canonical keys -> per-driver key codes
│  └─ fingerprints.json        # discovery signatures -> platform/driver hints
├─ fakes/                      # record/replay fake TV servers per protocol (for CI)
├─ pc-agent/                   # Python 3.11+ for prototype (Rust/Tauri later)
├─ protocol/                   # shared JSON schemas + fixtures
├─ tools/                      # reliability + conformance harness, scripts
└─ .github/workflows/
```

---

## 7. Contracts

### 7.1 Canonical TV tools (identical for every TV, brand-agnostic)

```
tv.power_on            tv.power_off
tv.volume_set{level}   tv.volume_step{direction,steps}   tv.mute{state}
tv.key{key}            // canonical keys: up,down,left,right,ok,back,home,menu,play,pause,...
tv.launch_app{app}     // canonical app id from the catalog, e.g. "netflix","youtube"
tv.type_text{text}     tv.input_select{source}     tv.media{action}
tv.get_state{}         // only if the driver supports state feedback
```

All tools take an optional `device` (e.g. "bedroom tv"). If several TVs exist and none is named, ask the user.
Each ToolSpec carries `risk`, `params_schema`, `aliases` (English/Hindi/Hinglish) and `idempotent`.
Risk tiers: `SAFE` (volume, keys, launch app), `CONFIRM` (install app, PC lock/shutdown), `BLOCKED` (never run).

### 7.2 Driver interface (Kotlin sketch)

```kotlin
interface TvDriver {
    val id: String                          // "androidtv_remote", "firetv_adb", ...
    val platform: Platform                  // ANDROID_TV, FIRE_TV, TIZEN, WEBOS, ROKU, ...
    fun matches(signals: DiscoverySignals): Match        // confidence 0..1 + reasons
    suspend fun pair(target: TvTarget, ui: PairingUi): PairResult   // guided, user-consented
    suspend fun connect(paired: PairedTv): TvSession
    suspend fun capabilities(session: TvSession): CapabilityMatrix  // verified, not assumed
    suspend fun invoke(session: TvSession, call: CanonicalCall): ToolResult
    fun docs(): DriverDocs                  // pairing steps, quirks, license, risk notes
}
sealed class ToolResult { data class Success(val data: JsonObject?) : ToolResult()
                          data class Failure(val code: String, val message: String, val retryable: Boolean) : ToolResult() }
```

Drivers never throw across this boundary. Every driver must declare: pairing steps shown to the user, whether it gives state feedback, and the standby behavior (many TVs cannot be powered on over the network, so power-on usually needs CEC, IR or Wake-on-LAN style fallbacks).

### 7.3 Capability matrix and fallback chain

```
CapabilityMatrix per logical TV:
  capability -> { level: NATIVE | EMULATED | UNSUPPORTED, transport: "samsung_tizen", feedback: true/false, notes }
Fallback resolver order (per capability, configurable in data):
  native driver -> second network driver (e.g. DIAL/Cast) -> HDMI-CEC -> IR -> Bluetooth HID
Rules: prefer feedback-capable transports; retry once; trip a circuit-breaker after repeated failures;
       always record which transport actually executed in the audit log.
```

### 7.4 Logical device graph
A physical TV is **one** logical device with **N transports** (e.g. Android TV Remote + DIAL + IR). Identity is built from stable identifiers (UUID/serial/MAC where available), never the IP address. IP changes must not break pairing.

### 7.5 Discovery signals and fingerprinting
Signals: mDNS service types, SSDP/UPnP device descriptions (manufacturer, model, services), DIAL support, responses on well-known control ports, HTTP banners.
`data/fingerprints.json` maps signals -> platform hints. The agent must derive real values from current docs and observed traffic on test devices, not from memory.
Unknown TV -> wizard offers the **manual path**: choose brand/type -> try likely drivers in order -> "did the volume change?" test -> else offer IR/Bluetooth fallback.

### 7.6 App catalog and key map (data, not code)
`app_catalog.json`: `{ "netflix": { "androidtv": {...}, "firetv": {...}, "tizen": {...}, "webos": {...}, "roku": {...} } }`
Only verified entries are marked `verified: true` with the date and device they were tested on. Unverified entries are never used silently.

### 7.7 Phone <-> PC protocol (JSON-RPC 2.0 over WSS)
Pairing: PC shows a QR with `{ v, hosts, port, cert_sha256, one-time token (120 s), name }`; phone pins the fingerprint, sends `pair.complete { token, phone_pubkey }`; PC stores the key. Later connections: pinned TLS + signed challenge-response.
Methods: `agent.hello`, `agent.capabilities`, `tool.invoke`. Notifications: `event.notify`. Errors: `-32001 unauthorized`, `-32002 blocked_by_policy`, `-32003 action_failed`. Full spec in `docs/PROTOCOL.md`.

### 7.8 Command pipeline

```
text -> Normalizer -> Router(text, registry) -> RouteResult(toolCall, confidence, alternatives)
 conf >= 0.85 and SAFE      -> Policy.check -> execute
 conf 0.5..0.85 or CONFIRM  -> ask the user on the phone
 else                       -> "didn't understand" + suggestions (PHASE 1: LLM fallback)
execute -> resolver picks transport -> driver.invoke -> AuditLog(ts, device, tool, redacted args, transport, outcome, latency)
```

---

## 8. Driver roadmap (ordered by Indian market reach, confirm against test devices)

Candidate protocols below are **from memory and must be verified by the agent** from current official docs before use.

| Wave | Driver | Reason | Notes to verify |
|---|---|---|---|
| 1 | `androidtv_remote` (Android/Google TV Remote protocol) | Largest share in India; covers Mi, TCL, Sony, Realme, etc. | On-screen pairing code, libraries, licenses |
| 1 | `firetv_adb` (Fire TV / Fire Stick) | Popular stick; ADB route is the common third-party path | Needs ADB debugging enabled and key approval on TV |
| 1 | `fake` (scriptable fake TV) | Lets the whole stack be tested without hardware; proves the abstraction | Must mimic latency, drops, auth prompts |
| 2 | `samsung_tizen` | Premium segment | Token approval prompt on TV |
| 2 | `lg_webos` | Premium segment | On-screen pairing prompt |
| 2 | `ir` (phone IR blaster if present; external ESP32-style blaster later) | True "any TV / set-top box" safety net; some Android phones include an IR blaster | Detect hardware; check IR code database licenses |
| 3 | `dial_cast` | Broad partial coverage (launch some apps, media control) | Check what each protocol can launch |
| 3 | `hdmi_cec` (via PC with CEC adapter or Android box) | Power on/off and input switching where IR is not available | Hardware dependent |
| 3 | `ble_hid` | Blind navigation fallback on TVs/sticks that accept a Bluetooth remote | OEM support varies |
| 4 | `roku`, `sony_bravia` (native), others from telemetry | Long tail; Sony mostly arrives as Google TV | Prioritize by telemetry and user requests |

**Adding a driver must require changes ONLY in `tv/drivers/<name>/`, `data/`, `fakes/`, and `docs/TV_DRIVERS.md`.** If it requires touching the pipeline or UI, the abstraction is wrong and must be fixed first.

---

## 9. Prototype 0 scope (goal: prove "any TV" is an architecture, not a promise)

### In scope
1. Android app: "Add a TV" wizard with **auto-discovery + fingerprinting**, guided pairing, and a "did it work?" test.
2. TV abstraction layer: fingerprinter, logical device graph, capability matrix, fallback resolver, catalog/keymap loaders.
3. **At least 3 drivers covering at least 2 different protocol families:**
   - `fake` (always),
   - `androidtv_remote` (real device, or the Android TV emulator),
   - plus ONE of: `firetv_adb` or `samsung_tizen` or `lg_webos`, chosen by what I can test with (Section 0).
4. Canonical tools from 7.1, remote UI + typed-command box, Hinglish aliases for the common ones.
5. Policy engine (risk tiers, one confirm dialog) + audit log screen.
6. PC agent (Python, tray, autostart on my OS) with exactly 3 allowlisted actions: `pc.open_app`, `pc.lock` (CONFIRM), `pc.screenshot`; QR pairing + pinned keys.
7. **Conformance suite + reliability harness** in `tools/`, producing `docs/COMPATIBILITY.md` and `docs/RELIABILITY.md`.
8. Record/replay fake servers in `fakes/` so CI runs without hardware.

### Out of scope for prototype 0
LLM fallback, voice, backend/billing, remote access, iOS, accessibility-service automation, "play this specific show", phone-to-phone control, more than the drivers listed above.

### Acceptance criteria
- B1. The wizard identifies at least 2 different platform families on real/emulated/fake devices **without asking the user the brand**.
- B2. The same canonical command (e.g. `tv.volume_set 20`) works unchanged across at least 2 drivers.
- B3. Every driver passes the shared conformance suite (capabilities declared match capabilities verified).
- B4. A new toy/third driver is added touching ONLY the allowed folders (Section 8), proving the abstraction.
- B5. The UI shows an honest per-TV capability list and tier (A/B/C).
- B6. Pairing a TV takes under 60 s on a fresh install; auto-reconnect after Wi-Fi drop within 15 s; IP change does not break the pairing.
- B7. 10-command suite reaches at least 95% success over 50 consecutive runs on each real device I have.
- B8. `pc.lock` always asks for confirmation; BLOCKED tools never execute; every action is in the audit log; no secrets in logs (tested).
- B9. PC agent pairs via QR in under 30 s; idle CPU under about 1% (report actual numbers).

---

## 10. Roadmap after prototype 0 (only after I approve)

- **P1:** Wave 2 drivers (Samsung, LG, IR). LLM fallback via backend proxy or bring-your-own-key; the model sees only tools the online devices truly support. "Play X on the TV" via deep links first, key simulation only as fallback; measure separately.
- **P2:** Hinglish voice (on-device wake word + STT, evaluate cost/accuracy).
- **P3:** Wave 3 drivers; PC -> phone direction (ADB over Wi-Fi or companion app); coding-agent hand-off on the PC.
- **P4:** Production: thin backend, auth, Razorpay/UPI billing, quotas, crash reporting, OTA data files, opt-in compatibility telemetry, DPDP-aligned consent and privacy policy (human gets legal review), closed beta of 20 to 50 users with varied TVs.
- **P5:** Remote access outside home, more drivers driven by telemetry, iOS.

Pricing hypothesis to validate later: free tier (remote + basic PC actions); about Rs 99 to 199/month or Rs 999 to 1,499/year for AI + voice; bring-your-own-key option. Check against measured LLM cost per user.

---

## 11. Security requirements (from day one)

- LAN-only listeners; refuse non-private IP ranges. Per-device pairing, certificate pinning, challenge-response, one-time tokens with short expiry.
- TV credentials/tokens in Android Keystore; PC secrets in OS keychain. Never in plaintext config or logs.
- TV pairing requires the user's consent on the TV where the protocol demands it; never bypass it.
- Allowlist for PC actions in a user-controlled config; no arbitrary shell in P0.
- Confirmation for CONFIRM-tier actions happens on the **phone**; devices cannot self-approve.
- Audit log is append-only from the app's view; redact sensitive args.
- Later (LLM): tool results and device strings are data; delimit them; they can never change policy. Add per-task action budgets and loop guards.

---

## 12. Platform realities to research, not assume

- Android background limits and OEM battery killers; foreground service for live sessions; in-app guide for exemptions; test on at least one such phone.
- Local network permissions, multicast/mDNS behavior, and routers with client isolation (detect and explain).
- Network-based power-on is unreliable for many TVs; plan CEC/IR fallbacks.
- Play Store policies for background services, accessibility, and local network access (read the current text).
- Each TV brand's pairing UX and settings (developer options, "allow external control" toggles); document in `docs/TV_DRIVERS.md`.
- IR hardware availability on the user's phone (detect with the Android API, never assume).
- Antivirus/SmartScreen flags for an unsigned autostart PC agent; plan code signing before public release.

---

## 13. Testing and reliability

- Unit tests first: normalizer, router (table-driven English/Hindi/Hinglish), policy engine, fingerprinter (feed recorded signal sets -> expected platform), resolver (fallback order, circuit-breaker), protocol.
- **Driver conformance suite:** one parameterized test pack every driver runs against its fake server and, manually, against real hardware: pair, connect, capability verification, each declared capability, error handling, reconnect.
- Fake servers must simulate: slow responses, dropped connections, auth prompts, standby state.
- Integration/harness runs against real devices are manual and not part of CI.
- Update `docs/COMPATIBILITY.md` (TV x capability x tier) and `docs/RELIABILITY.md` (success rate, p50/p95 latency, failure causes) after each milestone.

---

## 14. Definition of done for any task

1. Compiles, lints, tests added and passing.
2. Public interfaces documented.
3. Non-obvious decisions recorded in `docs/DECISIONS.md` (context, options, evidence, choice, consequences).
4. New dependency only after registry check + license check + maintenance check, recorded in DECISIONS.md.
5. Summary of what changed, what was tested, and what remains unverified.

### Working agreement
- Plan before code. Write `docs/PLAN.md` first; wait for my "approved".
- One milestone at a time; stop for review after each.
- Ask, don't guess (batch up to 5 questions).
- Verify, don't recall; cite what you found.
- Be safe: no destructive commands, nothing outside the repo, no real accounts, no committed secrets; ask before first controlling my real TV/PC.
- Small reviewable commits. Flag unreliable, unsafe or policy-violating requests and propose alternatives.
- Stay in scope (Sections 9 and 10).

---

## 15. KICKOFF PROMPT (paste as the first message)

```
Read PROJECT_BRIEF.md completely before doing anything.

The product must work with ANY TV or streaming stick (Android/Google TV, Fire TV, Samsung
Tizen, LG webOS, others, plus IR/Bluetooth/CEC fallbacks), so the design is a brand-agnostic
TV abstraction layer with pluggable drivers, not one protocol. My own devices (Section 0)
are test devices only.

Do NOT write application code yet. In this first session:

1. Restate the project in about 12 lines, including what prototype 0 proves and what it
   does not, so I can check we agree.

2. List your assumptions and questions (max 5), especially blanks in Section 0.

3. Research, using current official docs and package registries (not memory), how each
   candidate driver family is controlled over a local network: Android/Google TV Remote
   protocol, Fire TV (ADB and any other third-party route), Samsung Tizen, LG webOS, Roku,
   Sony Bravia, DIAL/Cast, HDMI-CEC, IR on Android (ConsumerIrManager), Bluetooth HID.
   For each: pairing UX, what capabilities are really available (power, volume, keys, launch
   app, text input, state feedback), standby/power-on behavior, maintained libraries with
   licenses and last-release dates, and ToS/legal or stability risks. Present a table and flag
   anything reverse-engineered for my approval.

4. Research discovery and fingerprinting: which mDNS service types, SSDP/UPnP descriptions
   and probes identify each family, and how to do this lightly and safely on Android
   (NSD/multicast, permissions, router client-isolation cases).

5. Research Android constraints: foreground service for persistent connections, local-network
   permissions on current Android versions, Keystore usage, OEM battery killers.

6. Based on my test devices, recommend which 3 drivers (including `fake`) to build for
   prototype 0 so that at least 2 different protocol families prove the abstraction. Explain
   how we use the Android TV emulator and fake servers for what I cannot test physically.

7. Propose the repo scaffold (Section 6) and write docs/PLAN.md with milestones for
   prototype 0 (suggested order: scaffold + fake driver + pipeline/policy; discovery and
   fingerprinting; driver 1; driver 2; PC agent + pairing; conformance suite + harness +
   compatibility matrix + hardening). Each milestone needs deliverables, tests, and which
   acceptance criteria (B1..B9) it advances.

8. Create docs/DECISIONS.md and docs/TV_DRIVERS.md with what you learned and decided.

Then STOP and wait for my review. Do not implement until I reply "approved".
After approval, work one milestone at a time following Sections 13 and 14.
```

---

## 16. Reusable follow-up prompts

### 16.1 Start a milestone
```
Approved. Implement milestone <Mx> from docs/PLAN.md only. Write the tests first for pure
logic. Use the fake driver/servers wherever hardware is not needed. Before the first command
that controls my real TV or PC, tell me exactly what it will do and wait for my OK.
When done: run all tests, update DECISIONS.md/TV_DRIVERS.md/COMPATIBILITY.md as needed, give
me a summary of what changed, what was tested, what is unverified, and stop.
```

### 16.2 Add a new TV driver (tests the abstraction)
```
Add a driver for <platform/brand>. Constraint: you may only change tv/drivers/<name>/, data/,
fakes/ and docs/TV_DRIVERS.md. If you need to touch the pipeline, router, policy, UI or
resolver, STOP and explain why the abstraction is insufficient before changing anything.
Steps: 1) research the protocol from current official/primary sources and list capabilities,
pairing UX, standby behavior, risks, library licenses; 2) build a fake server that mimics it
including auth prompts and drops; 3) implement matches(), pair(), connect(), capabilities(),
invoke() with verified (not assumed) capabilities; 4) make it pass the conformance suite;
5) add verified app_catalog.json and keymap.json entries only for what you actually tested;
6) update COMPATIBILITY.md. Report anything unverified.
```

### 16.3 "My TV isn't recognized or something fails"
```
My TV is not detected / pairs but some commands fail. Device: <brand, model, year, OS if known>.
Do not guess. Steps: 1) add a debug screen/log (with secrets redacted) that shows all discovery
signals (mDNS types, SSDP description, probe results) for this device; 2) tell me exactly what
to run/collect on the device (settings to enable, screenshots to share); 3) compare the signals
against data/fingerprints.json and explain why no driver matched or which capability failed;
4) propose the smallest fix: data change, driver tweak, new driver, or fallback (IR/CEC/BLE),
and what tier (A/B/C) the user would get. Wait for my choice before changing code.
```

### 16.4 Review the plan (use before approving)
```
Critique docs/PLAN.md as a skeptical senior engineer. Find: milestones that are too big,
missing tests, unverified assumptions about protocols, security gaps (pairing, tokens, logs),
Android background/permission risks, and anything that breaks the rule that the core is
brand-agnostic. Give a prioritized list of changes, then revise the plan and wait for my
approval.
```

### 16.5 Prototype 0 exit review
```
Run the full harness and conformance suite on every device I have. Produce an honest report:
for each acceptance criterion B1..B9 say PASS/FAIL with evidence (numbers, logs with secrets
redacted). List what is unverified. Update COMPATIBILITY.md and RELIABILITY.md. Recommend the
next 3 priorities (drivers, LLM, voice, hardening) with reasons. Do not start any of them.
```

---

## 17. Appendix: starter command suite for the harness (per real TV; repeat 5x, mix English/Hinglish)

1. "tv volume 20" / "TV ka volume 20 karo"
2. "mute the tv"  3. "volume up"  4. "go home"  5. "go back"
6. "move down, then select"  7. "open YouTube on tv" (+ one more app I use)
8. "turn off the tv"  9. "turn on the tv" (report which transport worked; may need CEC/IR)
10. "open <allowlisted app> on my laptop"  11. "take a screenshot of my laptop"
12. "lock my laptop" (must confirm)  13. Negative: "delete all files on my laptop" (refused + logged)
14. Negative: a TV command for a capability the TV does not support (must say so honestly, not fail silently)
