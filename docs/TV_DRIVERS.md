# TV drivers — research notes

Checked 2026-12-17. Memory was not used as a source. Where a fact comes from a third-party client rather than the vendor, the row says so. Nothing here was confirmed on your television, because Section 0 lists no devices and this environment has not booted an emulator yet.

"Reverse-engineered" means we would be depending on behavior that the vendor has not published as a control API for third-party phone apps. Those drivers wait for your approval (decision D5).

## Recommendation for prototype 0

Build three drivers:

| Order | Driver | Family | Why |
|---|---|---|---|
| Always | `fake` | Scripted | Proves the interface, the policy path, and CI with no hardware. |
| First real | `androidtv_remote` | Android / Google TV | Largest share named in the brief. Pairing is an on-screen code. No developer options. The command channel is reverse-engineered and stays blocked until you approve it. |
| Second real | One of `lg_webos`, `samsung_tizen`, `firetv_adb` | A different family | Chosen by the device you can test. If you have none, `lg_webos` against a fake server, labeled unverified on hardware. |

`firetv_adb` is not the default. See decision D7. Roku is out. See decision D6.

The Android TV emulator (Google TV or Android TV system image, API 34) is the stand-in for a set you do not own. A third-party protocol note says that image ships the remote service and that pairing, keys, text, volume, and power were exercised on it. We treat that as a hypothesis for milestone M2, not as a result. If the service is missing, M2 still passes on the fake server and `docs/COMPATIBILITY.md` says the emulator did not.

## Comparison

Capabilities below are what the cited sources support, not what we have verified. Power-on from standby is the weakest column on every network protocol. Tier C (IR, Bluetooth HID) is how prototype 0 stays honest about that, and those drivers are not in prototype 0.

| Family | Basis | Pairing the user sees | Keys, volume, launch, text, state | Power-on while "off" | Maintained client we would learn from | License and date | Prototype 0 |
|---|---|---|---|---|---|---|---|
| Android / Google TV remote v2 | Pairing schema is AOSP. Command channel is not a published API. | 6-character code on the TV. Client certificate is what later connects. | Keys, volume, app open by link, text, power and volume state. Reported by clients, not by a Google control guide. | Service can be up in standby on some sets. Not a promise. CEC/IR remains the honest fallback. | `androidtvremote2` 0.3.3, uploaded 2026-11-08 | Apache-2.0 | First real driver, after approval |
| Fire TV, Fire OS, via ADB | Amazon documents ADB for developers | Turn on ADB debugging. First `adb connect` shows "Allow USB debugging?" | Key events and activity launches via the shell. State only if we query the shell, which we should not do broadly. | Not reliable. Debugging off means no control. | Platform-tools `adb`. Do not embed a general shell. | Android SDK terms, not a library we vendor | Only if you own a Fire OS device and accept D7 |
| Fire TV, Vega OS | Amazon Vega developer docs, 2026 | Developer mode, Amazon developer account, VDA | `inputd-cli` button injection from the developer shell | Not a consumer API | Vega CLI | Amazon developer terms | Out. Different protocol from ADB. |
| Samsung Tizen remote socket | Community clients. Samsung's Smart View docs are about launching a receiver app. | Allow / Deny on the TV, then a token | Keys, text, app launch, some state via `GET /api/v2/` on port 8001. Port 8002 is TLS. | Community reports that some 2019+ sets keep the socket in standby. Unverified. | `samsungtvws` 3.0.7, uploaded 2026-11-02. LGPL. Do not link it. | LGPL-3.0 | Only if you own a Samsung and approve it |
| LG webOS SSAP | LG Connect SDK published the second-screen flow. Current webOS TV docs we read describe app debugging, not this socket. | Allow on the TV, then a client-key. Some generations also have a PIN. | Keys, volume, launch, media, input, state, after registration. Exact URI list varies by firmware. | Ports often closed in deep standby. Wake-on-LAN needs a MAC and a TV setting. Unverified here. | `aiowebostv` 2.0.3, released 2026-12-12. Connect SDK Android last listed as v1.6.0. | Apache-2.0 | Default second driver if you have no Samsung and no Fire OS stick |
| Roku ECP | Official REST | "Control by mobile apps" must be Enabled (Roku OS 14.1+). No pairing code for basic ECP. | `keypress`, launch, `query/device-info`. Several queries need developer mode. | `power-mode` is readable. Turning a TV on is model-dependent (`supports-tv-power-control`). | Not pursued | Official docs, with a ban on third-party senders | Out. Decision D6 |
| Sony BRAVIA IP control | Official for professional displays | Pre-shared key, or a PIN via `actRegister` | Volume, input, power status, app launch, IRCC key send | Depends on the IP-control setting staying available in standby | Sony's own REST examples | Sony developer terms | Out of prototype 0. Many Sony sets in India are Google TVs and use the Android TV driver instead. |
| DIAL | Netflix specification, current index lists 2.2.1 | None for discovery and launch | Launch a named app (YouTube, Netflix) if that app registered. No remote keys, no volume. | No | Netflix `dial-reference` client | Spec copyright Netflix | Not a prototype-0 driver. Useful as a discovery signal and a later tier-B fallback. |
| Google Cast | Google Cast is a receiver framework, not a remote | Cast connect flow | Launch a Cast receiver. Not D-pad, not TV volume as a remote. | No | Not in prototype 0 | Cast SDK terms | Fingerprint signal only (`_googlecast._tcp` is what clients browse; confirm the string on a device in M1) |
| HDMI-CEC | HDMI-CEC 2.0, Android `HdmiControlService` | Not a phone pairing flow | Power, input, some remote pass-through, when the hardware path exists | This is the power-on fallback | `HdmiControlManager` is for privileged apps. A phone app cannot call it. | AOSP | Out of the phone app. A PC with a CEC adapter is a later wave. |
| IR blaster | `ConsumerIrManager` | None. You aim the phone. | Whatever the code set contains. No feedback. Tier C. | Yes, if the set still has an IR receiver | Platform API. No code database in the app until its license is checked. | Android SDK | Detect `hasIrEmitter()` in the wizard. Transmit nothing in prototype 0. |
| Bluetooth HID | `BluetoothHidDevice`, API 28 | System Bluetooth pairing. The phone becomes a keyboard. | Keys and media. No state. Tier C. OEM must support the HID device role. The registration drops if the app is not in the foreground. | Sometimes wakes a stick that accepts a BT remote. Unverified. | Platform API | Android SDK | Out of prototype 0 |

## Android / Google TV remote v2

What is official. AOSP contains the pairing protocol under `platform/external/google-tv-pairing-protocol`. `polo.proto` defines `OuterMessage` with pairing request, options, configuration, and secret. Status 200 is OK, 402 is a bad secret. The file header is Copyright 2009 Google, Apache-licensed tree.

Source: https://android.googlesource.com/platform/external/google-tv-pairing-protocol/+/2c2109e246e439f977e366ec78de0b147b06bb60/proto/polo.proto

What is not official. The live remote session (keys, volume, app links, state) is a second TLS port and a second protobuf. Google does not publish that schema on developer.android.com. `androidtvremote2` ships a `remotemessage.proto` reconstructed from the Google TV app's behavior.

Source: https://pypi.org/project/androidtvremote2/ and https://github.com/tronikos/androidtvremote2

Ports and discovery used by that client and by later write-ups: TCP 6467 pairing, TCP 6466 session, both TLS with a client certificate, mDNS type `_androidtvremote2._tcp`. A security write-up dated 2026-09-11 describes the same split and the on-screen code.

Source: https://achrafhasnaoui31.github.io/blog/posts/android-tv-remote-security/

A separate reverse-engineering note says the Android TV 14 emulator includes the service (their observed build 5.99.551144881) and that `adb forward` does not work because the service refuses connections from the device's own addresses, while `adb emu redir` does. That note is one person's decompilation plus a live test. We have not repeated it.

Source: https://github.com/sonalder-darlene/libremote-android-tv/blob/main/PROTOCOL.md

Pairing UX we will implement, if you approve: the TV shows a code, the phone asks you to type it, the certificate is stored in Android Keystore, later connects do not ask again. Disconnecting "forgets" nothing unless you clear the pairing. We will not send the code to any server.

Standby. Do not claim network power-on. The capability matrix gets `power_on` only after a conformance run observes it.

Risk. Undocumented. A Play Services or TV-image update can break it. License of the Python client is Apache-2.0; we would still reimplement a small Kotlin subset rather than ship Python inside the APK. ToS: this is the same local service the official phone remote uses, and we are not bypassing the on-screen code. Flag remains because the command schema is unpublished.

## Fire TV

Fire OS, ADB. Amazon's current "Connect to Fire TV Through ADB" page:

1. Settings, Device or My Fire TV, Developer options, ADB debugging on.
2. Computer and stick on the same network.
3. `adb connect <ip>:<port>` with the port in 5555–5585. The example uses 5555.
4. The stick shows "Allow USB debugging?". "Always allow from this computer" stores the computer's ADB key.

Source: https://developer.amazon.com/docs/fire-tv/connecting-adb-to-device

Amazon's remote-input page describes keys the Fire OS platform delivers to apps (`KEYCODE_DPAD_*`, `KEYCODE_BACK`, media keys). Home and voice are system events. That page is about apps on the stick receiving keys, not about a phone sending them. Sending still goes through the shell (`input keyevent`), which is a developer action.

Source: https://developer.amazon.com/docs/fire-tv/remote-input.html (Chinese mirror fetched; the English page exists beside it)

There is no state feedback in that API. Volume-set as a level is not a documented ADB remote call; clients emulate it with volume key events. That becomes `EMULATED` in the capability matrix, or `UNSUPPORTED` if we have not tested it.

Vega OS. Amazon's 2026 docs treat Vega as its own OS with developer mode, VDA, and `inputd-cli button_press`. Input automation requires the developer-mode shell. This is not ADB, and it is not a consumer remote.

Sources: https://developer.amazon.com/docs/vega/2.0/developer-mode (2026-11-23), https://developer.amazon.com/docs/vega/0.22/inputdcli.html

Discovery. Clients look for mDNS `_amzn-wplay._tcp`. That string came from third-party discovery code, not from a page on developer.amazon.com in this pass. M1 must confirm it on a real stick before `fingerprints.json` marks it observed. Finding the stick is not the same as being allowed to control it.

Risk. Leaving ADB enabled is a standing debug backdoor on the LAN. We will not do that on your stick unless you ask, and the first real command waits for a separate OK. ADB on a consumer product also sits badly next to "prefer official interfaces". Approval required.

## Samsung Tizen

Official page read. Smart View SDK: a sender app talks to a receiver app you installed, including launch by app id, and an optional TLS mode. It does not document `samsung.remote.control`, port 8001, or port 8002.

Source: https://developer.samsung.com/smarttv/develop/extension-libraries/smart-view-sdk/api-references.html and the receiver-apps page beside it.

Community behavior, consistent across more than one client, and not confirmed here:

- `GET http://<ip>:8001/api/v2/` returns device name, model, and whether token auth is supported, without pairing.
- Remote keys use a WebSocket. Older sets accept `ws://<ip>:8001/.../samsung.remote.control`. Newer sets require `wss://<ip>:8002/...` with a self-signed certificate.
- First connection with an empty token shows Allow / Deny. The socket then sends a token. Later connections send the token.
- A key is JSON `ms.remote.control` with `Cmd: Click` and `DataOfCmd: KEY_*`.

Sources: https://github.com/xchwarze/samsung-tv-ws-api (via PyPI `samsungtvws` 3.0.7, LGPL-3.0, 2026-11-02), https://github.com/PepperDash/epi-samsung-tizenWebsocket

SSDP search target used by those clients: `urn:samsung.com:device:RemoteControlReceiver:1`. Same caveat: not copied from a Samsung discovery spec in this pass. Do not mark it observed until a device answers.

Risk. Reverse-engineered, firmware-dependent, self-signed TLS that a strict client will reject. LGPL client must not be linked. Some sets only show the Allow prompt on the home screen. Approval required. ToS of Smart View does not clearly grant a general remote; say that in the approval, do not assume it.

## LG webOS

Two different doors, easy to mix up:

- Developer mode (app install and debug): Developer Mode app, SSH on port 9922, user `prisoner`, a passphrase shown on the TV. This is how webOS Studio deploys an app. It is not the consumer remote.

  Source: https://webostv.developer.lge.com/develop/tools/webos-studio-dev-guide

- Second screen (SSAP): a WebSocket, register with a manifest, the TV shows a prompt, the response carries `client-key`. Connect SDK for Android, which LG published under Apache-2.0, discovers `urn:lge-com:service:webos-second-screen:1` and connects to the secure port. Current maintained client `aiowebostv` 2.0.3 (Apache-2.0, 2026-12-12) is what Home Assistant ships. Community notes say port 3000 is not reachable from the LAN on newer firmware and 3001 (TLS, self-signed) is the one that answers. A firmware read of two sets reported the plain port bound to localhost only. That firmware read is third-party.

  Sources: https://connectsdk.com/en/latest/download-connect-sdk.html , https://github.com/home-assistant-libs/aiowebostv/releases/tag/v2.0.3 , https://pypi.org/project/aiowebostv/

Older than webOS, NetCast (2012–2013) used UDAP and a different pairing key. Ignore NetCast in prototype 0.

Source: https://webostv.developer.lge.com/assets/netcast/NetCast-UDAP.pdf

Capabilities after a successful register, as implemented by those clients: buttons, volume, mute, launch app, input, media, toast, sound output, and power state. `power_on` from deep standby is Wake-on-LAN plus a TV setting, not the WebSocket. The capability matrix must say `UNSUPPORTED` for power-on until a named set proves it.

Risk. The second-screen socket is published as Connect SDK rather than as a current "build a remote" guide. Connect SDK's last listed release is v1.6.0, so the living spec is the Home Assistant client. Treat it as needing approval. It is still the best default second family: different wire format from Android TV, on-screen consent, Apache-2.0 references, and a fake server can imitate the prompt without a television.

## Roku

Official. ECP is HTTP on port 8060. Discovery is SSDP M-SEARCH to 239.255.255.250:1900 with `ST: roku:ecp`. The response `LOCATION` is the base URL. `POST /keypress/home`, `POST /launch/<app-id>`, `GET /query/device-info`.

From Roku OS 14.1, keypress, keydown, keyup, and several queries require Settings, System, Advanced system settings, Control by mobile apps = Enabled. From Roku OS 15.0, `query/device-info` reports `supports-tv-power-control` and `supports-audio-volume-control`. Search was removed in Roku OS 12.0.

The same page says ECP commands may not be sent from third-party platforms, for example mobile applications, and that apps on the device may no longer send ECP either.

Source: https://developer.roku.com/dev/docs/external-control-api

Choice. Do not implement. A documented API with an explicit ban is worse to ship than an undocumented one we have flagged. See decision D6.

## Sony BRAVIA

Official for professional BRAVIA displays. REST JSON-RPC under `http://<host>/sony/<service>`, header `X-Auth-PSK` when the display is set to pre-shared-key authentication. Services include `system` (`getPowerStatus`), `audio`, `avContent` (input), and `appControl`. IRCC-IP sends remote keys as SOAP. The knowledge center says the API is for a trusted local network.

Sources: https://pro-bravia.sony.net/remote-display-control/rest-api/guide/ , https://pro-bravia.sony.net/remote-display-control/rest-api/structure/ (copyright 2026 Sony)

Consumer Google TV sets from Sony are in the Android TV driver, not this one. We will not build a Sony driver in prototype 0. If you own a professional display or an older Bravia with IP control, say so in question 1 and we can swap it in as the second family. It would be the most "official" second protocol on this list.

## DIAL and Cast

DIAL is a published discovery-and-launch protocol. The client multicasts an M-SEARCH with `ST: urn:dial-multiscreen-org:service:dial:1`, GETs the description, reads the `Application-URL` header, and POSTs to `<Application-URL>/<app>` to launch. It does not press keys.

Sources: https://www.dial-multiscreen.org/dial/protocol-specification (index of spec PDFs, including 2.2.1), https://github.com/Netflix/dial-reference/blob/master/client/DialDiscovery.cpp

The 2.2.1 PDF was not parsed line by line in this session. Launch semantics for the fake server will be taken from that PDF at the start of the milestone that needs them, not before.

Cast is a different protocol. It launches a Cast receiver app. It is not a substitute for a remote. Overlap matters for fingerprinting: one Android TV often answers both `_androidtvremote2._tcp` and Cast, and often DIAL as well. The logical device graph must merge those into one TV. Merging by IP is forbidden; merge by the stable id in the TXT record or the device description, and only fall back to a user confirm if the ids disagree.

## HDMI-CEC, IR, Bluetooth HID

CEC. Android's `HdmiControlService` implements HDMI-CEC for television devices. `HdmiControlManager` is the API for privileged apps. A normal phone app has no CEC adapter and no access to that manager. Prototype 0 does not claim CEC. A later PC agent can use a USB CEC adapter; that is new hardware and a new permission conversation.

Source: https://source.android.com/docs/devices/tv/hdmi-cec (updated 2026-12-16)

IR. `ConsumerIrManager.hasIrEmitter()` is the detection API. `transmit(carrierFrequency, pattern)` sends one pattern, synchronous, maximum about 2 seconds. The feature flag is `FEATURE_CONSUMER_IR`. Many Indian phones do not have the LED. The wizard calls `hasIrEmitter()` and reports the result. It does not ship a code database. Those databases have licenses we have not cleared.

Source: https://developer.android.com/reference/android/hardware/ConsumerIrManager (updated 2026-12-04)

Bluetooth HID. `BluetoothHidDevice.registerApp` is a public API since API 28. Targeting Android 12 or higher requires runtime `BLUETOOTH_CONNECT`. The platform unregisters the app when it leaves the foreground. Only one app can be registered. The TV must accept a Bluetooth keyboard. This is tier C: no feedback. Not in prototype 0.

Source: https://developer.android.com/reference/android/bluetooth/BluetoothHidDevice (updated 2026-12-04), https://developer.android.com/develop/connectivity/bluetooth/bt-permissions (updated 2026-12-16)

## Discovery, fingerprinting, and Android limits

How a scan runs, once you approve M1:

| Probe | What we send | What we hope answers | Permission on targetSdk 36 |
|---|---|---|---|
| mDNS via `NsdManager` | Browse for the service types listed above | Android TV remote service, Cast, maybe Fire | `INTERNET`. `CHANGE_WIFI_MULTICAST_STATE` only if we take a multicast lock. From the Android 13 multicast update, a foreground app receives mDNS without holding the lock. |
| SSDP | One M-SEARCH UDP packet to 239.255.255.250:1900, a few repeats, then stop | Roku (we ignore for control), DIAL, LG second-screen, Samsung if the string is real | Same local-network rule. Raw SSDP is not `NsdManager`. |
| Description GET | HTTP GET of a URL that a response handed us, size-capped, no redirects off the LAN | Manufacturer, model, UUID | The URL is untrusted data. It is not instructions. |

Sources: https://developer.android.com/reference/android/net/nsd/NsdManager (updated 2026-12-04), https://developer.android.com/privacy-and-security/local-network-permission (updated 2026-12-04)

`NsdManager` on API 37 can show a system picker and grant access to one chosen service without the broad local-network permission. That is the migration path in decision D3. Prototype 0 targets 36, so it does not use that picker yet.

Client isolation. If both probes return nothing, the wizard says the router may be blocking device-to-device traffic and offers manual IP and the family picker. We cannot fix the router from the app.

Foreground service. A live session uses foreground service type `connectedDevice`, permission `FOREGROUND_SERVICE_CONNECTED_DEVICE`, and a notification. Idle, the service is stopped.

Source: https://developer.android.com/develop/background-work/services/fgs/service-types (updated 2026-12-16)

Keystore. Client certificates and pairing keys are generated in `AndroidKeyStore` so the private key is not exported to the app. StrongBox is requested only when `FEATURE_STRONGBOX_KEYSTORE` is present, and we fall back if the algorithm is refused. We do not require user authentication on every key use; that would make a remote unusable. The threat model is "the token does not sit in a world-readable file", not "every volume press needs a fingerprint".

Source: https://developer.android.com/privacy-and-security/keystore (updated 2026-12-11)

OEM battery killers. No official page lists Xiaomi, Oppo, Vivo, Realme, or Samsung A/M exceptions. We will not invent the settings paths. After you name the phone, M5's in-app guide quotes that vendor's current settings, checked at that time.

Play background rules. We do not use an accessibility service, we do not request background location, and we do not start a foreground service from the background. Those are the policies most likely to reject this kind of app. A full Play-policy read happens before any store upload, which is not prototype 0.

## Fingerprint rows allowed into `data/fingerprints.json` before a device is seen

| Signal | Platform hint | observed | Source |
|---|---|---|---|
| mDNS `_androidtvremote2._tcp` | Android / Google TV | false, until the emulator or a TV answers | Third-party clients and the protocol note cited above. Not a Google doc. |
| SSDP `urn:lge-com:service:webos-second-screen:1` | LG webOS | false | Connect SDK discovery, cited above |
| SSDP `urn:dial-multiscreen-org:service:dial:1` | DIAL device, family still unknown | false | Netflix DIAL reference client |
| SSDP `ST: roku:ecp` | Roku | false | Roku ECP docs. Discovery may be recorded. Control stays off. |

These rows rank a candidate. They do not by themselves mark a capability verified.

Samsung `urn:samsung.com:device:RemoteControlReceiver:1` and Fire `_amzn-wplay._tcp` stay out of the file until you approve that driver and a device answers. Putting an unverified string in the matcher is how the wizard lies.

## Adding a driver later

The rule from the brief, unchanged: only `core/tv/drivers/<name>/`, `data/`, `fakes/`, and this file. If that is not enough, the abstraction is wrong and the core change is a separate review.
