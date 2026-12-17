# Decisions

Format for each entry: context, options, evidence, choice, consequences. Sources were read on 2026-12-17. Protocol detail lives in `docs/TV_DRIVERS.md`.

Entries D1–D8 are proposed so you can object before code. Nothing here has been implemented.

## D1. Follow the brief's stack

Context. The product is a phone hub on the home LAN, plus an optional PC agent. Prototype 0 has to discover TVs, pair, and send canonical commands.

Options. A web app in the browser. A Kotlin Android app plus a Python agent, as the brief specifies. A single Python desktop app.

Evidence. The browser cannot hold a foreground TV session, use the Android Keystore, transmit IR, or register a Bluetooth HID. The brief's acceptance tests are phone and PC tests. Section 2 says Android-first.

Choice. Kotlin Android app and a Python 3.11 PC agent. No web UI for prototype 0.

Consequences. You install an APK (debug build) and, separately, the PC agent. There is no site to open. The GitHub repo is the deliverable until you want a Play listing.

## D2. Pure logic in a JVM module

Context. Section 13 requires unit tests for the normalizer, router, policy, fingerprinter, resolver, and protocol before any device is involved. Section 6 draws those packages inside `android/app`.

Options. Keep everything in the Android module and use Robolectric. Extract `:core` as a plain JVM module that the app depends on.

Evidence. Robolectric still pulls Android stubs into tests that do not need them, and it is slower. The brief also says boring tech and pure logic tested first. A new driver is forbidden from editing the pipeline; that rule is easier to enforce when the pipeline is a module with no Android imports.

Choice. `:core` is Kotlin JVM. The Android app module keeps UI, the foreground service, NSD, sockets that need Android permissions, and Keystore.

Consequences. The tree differs from the picture in section 6 by one module. Package names inside `:core` still match the brief (`pipeline`, `policy`, `tv/core`, `tv/drivers`). Driver authors still may not edit the pipeline.

## D3. minSdk 26, targetSdk 36, compileSdk 36

Context. The app must run on low and mid-range Indian phones and still be eligible for Play later.

Options. Target 36 now. Target 37 to opt into Android 17 local-network enforcement immediately. Stay on an older target until the prototype is done.

Evidence. Google Play, read 2026-12-17: new apps must target Android 16 (API 36) or higher, rule in force since 31 Aug 2026. Source: https://developer.android.com/google/play/requirements/target-sdk

Android 17 (API 37) gates local-network sockets behind `ACCESS_LOCAL_NETWORK`, but only for apps that target 37. Apps that target 36 or lower still get local-network access with `INTERNET`. Source: https://developer.android.com/privacy-and-security/local-network-permission (updated 2026-12-04).

`BluetoothHidDevice` arrived in API 28. IR (`ConsumerIrManager`) is older. Prototype 0 does not ship the Bluetooth or IR drivers.

Choice. minSdk 26 (Android 8.0), target and compile 36. Do not request location permission. Document the API 37 migration (`ACCESS_LOCAL_NETWORK` at runtime) as a required change before targetSdk moves to 37. It is not part of prototype 0.

Consequences. On Android 17 devices the app, because it targets 36, is not yet forced through the new permission. That is allowed. We do not pretend it has been tested on Android 17. Phones below Android 8 are out of scope.

## D4. Discovery stays passive

Context. Principle 6: discovery is light and passive, on the local network only. Routers with client isolation drop multicast.

Options. mDNS and SSDP only, plus a description fetch for devices that answered, plus manual IP. A subnet port scan when multicast returns nothing.

Evidence. A scan of every host on the LAN is the behavior the brief tells the fingerprinter not to do. It is also slow, noisy, and easy to get wrong on a guest network. Manual IP covers the isolation case and makes the failure visible.

Choice. No subnet scan, no credential probe, no connection to a host that did not announce itself or that you did not type. One short M-SEARCH and one NSD browse, then stop.

Consequences. A TV that stays silent until poked will not appear until you enter its IP or use the manual family picker. The wizard says that, instead of scanning.

## D5. Reverse-engineered drivers need a yes before code

Context. Principle 7: for a community or reverse-engineered protocol, record the risk and get approval before depending on it.

Options. Start `androidtv_remote` immediately because Home Assistant ships it. Wait.

Evidence. The pairing messages are in AOSP (`polo.proto`, Apache, Google). The remote-control protobuf used on port 6466 is not published as a Google developer document. The maintained client `androidtvremote2` 0.3.3 (Apache-2.0, uploaded 2026-11-08) describes itself as the protocol the Google TV phone app uses. That is interoperability with an undocumented service, which is the definition the brief wants flagged.

Samsung's key-control WebSocket and LG's SSAP second-screen socket are in the same bucket. Official Samsung Smart View docs describe launching a receiver app, not a general remote. LG's current webOS Studio docs describe developer-mode SSH for app deployment, which is a different door. Details and links are in `docs/TV_DRIVERS.md`.

Choice. No driver except `fake` is implemented until you approve the specific protocols in question 4 of `docs/PLAN.md`. Research in `docs/TV_DRIVERS.md` is not that approval.

Consequences. M2 and M3 cannot start on the strength of this document alone.

## D6. Roku ECP is out of the product until a legal review

Context. Roku's External Control Protocol is a documented REST API on port 8060, which makes it tempting as a clean second family.

Options. Build it for prototype 0. Use it only inside a fake, never on a device. Leave it out.

Evidence. Roku's own ECP page says support for sending ECP from inside a Roku app has been discontinued, and: "In addition, ECP commands may not be sent from 3rd-party platforms (for example, mobile applications)." Source: https://developer.roku.com/dev/docs/external-control-api (fetched 2026-12-17).

Choice. No Roku driver in prototype 0, and no "just for a demo" client that sends `keypress` from the phone. Revisit only if you accept the legal risk in writing. It is already wave 4 in the brief.

Consequences. We lose an officially documented protocol as the easy second family. The second family will be LG SSAP, Samsung's socket, or Fire TV ADB, each of which has its own risk, chosen by what you can test.

## D7. Fire TV ADB is not the default second driver

Context. The brief lists `firetv_adb` as a wave-1 candidate because Fire sticks are common in India.

Options. Default to ADB when Section 0 is blank. Prefer a protocol that does not open a debug shell.

Evidence. Amazon's Fire TV docs tell a developer to turn on ADB debugging and approve "Always allow from this computer" at `adb connect <ip>:5555`. That is a development tool. The same docs do not describe a consumer remote API. Source: https://developer.amazon.com/docs/fire-tv/connecting-adb-to-device

Amazon's 2026 Vega OS docs describe a different stack. Input injection there is `inputd-cli` through the Vega developer shell, not ADB. Source: https://developer.amazon.com/docs/vega/0.22/inputdcli.html and https://developer.amazon.com/docs/vega/2.0/developer-mode (updated 2026-11-23). An ADB driver misses those sticks.

An ADB session can do more than a remote. A driver that shells out is one bug away from violating "no arbitrary shell".

Choice. Build `firetv_adb` in M3 only if a Fire OS device is the one you can test, and only after you accept the debugging-port requirement. The driver, if built, allowlists key codes and one app-launch intent. It does not expose a shell to the router.

Consequences. If your only extra device is a new Vega stick, prototype 0 cannot give it tier A. Tier C (IR or Bluetooth HID) stays a later wave.

## D8. Secrets, logs, and the PC allowlist

Context. Section 11 applies from day one, including the prototype.

Options. A single JSON config with tokens in the repo's `.gitignore`. Keystore and OS keychain.

Evidence. Android Keystore keys are not exported to the app process. Source: https://developer.android.com/privacy-and-security/keystore (updated 2026-12-11). The brief forbids plaintext tokens and forbids the PC from accepting a command that did not come from a paired phone.

Choice.

- TV client certificates and PC pairing keys: Android Keystore (`AndroidKeyStore` provider). Prefer hardware backing when `getSecurityLevel()` says so. Do not require StrongBox; many mid-range phones do not have it.
- Audit log: Room, append-only from the app's point of view, arguments passed through a redactor before insert. A test fixture secret must not be readable back.
- PC: listen on a private address only. Three tools. `pc.lock` and any later CONFIRM tool wait for a phone confirmation message. The PC process has no button that approves itself.
- `samsungtvws` is LGPL-3.0. Do not link it into the app. If a Samsung driver is approved, write a small client for the messages we have tested, and record the license of every line we copy.

Consequences. Pairing state does not survive "clear app data", which is the right failure. Users pair again. We do not add SQLCipher in prototype 0; the audit log holds redacted text, not credentials, and SQLCipher would cost APK size.

## D9. Foreground service only while a session is live

Context. Section 2 wants near-zero idle battery. Section 12 warns about OEM killers.

Options. A permanent foreground service. A service only while at least one TV or the PC is in a live session.

Evidence. Android's `connectedDevice` foreground-service type is the documented type for a network connection to an external device. It requires `FOREGROUND_SERVICE_CONNECTED_DEVICE` and a call to `startForeground` with that type. Source: https://developer.android.com/develop/background-work/services/fgs/service-types (updated 2026-12-16). Starting a foreground service from the background is restricted from Android 12 on. OEM battery managers are not covered by that page and must be tested on a real phone.

Choice. No process and no notification when nothing is connected. A `connectedDevice` foreground service, with a visible notification, only after you start a session or the app is reconnecting inside the 15-second budget. Reconnect is not promised after the OEM has killed the app. The in-app guide tells you how to exempt it, once we know your phone.

Consequences. B6's 15-second reconnect is specified for a drop during a live session, not for a phone that Doze-killed the app overnight. Those are different tests, and the reliability doc will keep them apart.

## D10. Catalog entries start unverified

Context. Section 7.6: unverified launch IDs are never used silently.

Choice. `app_catalog.json` may contain a row only after a conformance run on a named device, or as `verified: false`, in which case the UI says the app launch is not confirmed. YouTube is the first candidate because you named it in the examples. The second app waits for question 5.

Consequences. "Open Netflix" fails honestly until someone tests it on a specific TV.

## D12. Prototype 0 starts with Android TV only

Context. On 2026-12-17 you said to go for Android TV first in prototype 0.

Choice. The real driver in this slice is `androidtv_remote`. LG, Samsung, and Fire TV are not built. The in-process set stands in for a television. Volume-set is emulated with `KEYCODE_VOLUME_UP` and `KEYCODE_VOLUME_DOWN`, because `remotemessage.proto` in androidtvremote2 0.3.3 has no absolute volume field on the client. YouTube's link is verified only against that fake. Netflix is stored unverified and is not sent.

Consequences. Acceptance criteria that need a second protocol family (B1 on two families, B2 across two real drivers, B4) are not claimed. B7 is not claimed. The bench is Python because this machine has JDK 21 and no Android SDK, and the slice had to run its tests here. The Kotlin phone app remains the product shape in D1 and is the next build once this behavior is accepted.

## D11. GitHub repo timing

Context. You asked for a new repository on your GitHub after a tested prototype. The brief says not to implement until you approve the plan.

Choice. This plan is committed on the working branch. The GitHub repository `Kshitij-Jindal-1/orbit` is created only after prototype 0's automated tests pass, and only with the visibility you choose (question 5). Default if you say nothing later: public, matching your other repositories, with no secrets in the tree.

Consequences. There is nothing to clone on github.com yet.
