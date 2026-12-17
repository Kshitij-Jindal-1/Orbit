# Competitor search

Checked 2026-12-17. This is a search, not a claim that nothing else exists. Play Store has no public full-text API, so coverage is the vendor pages, store listings, and GitHub repositories that the queries returned.

The sentence used as the test: one ordinary request that plays a named show on the TV and saves a file into a project on the PC, and the same app can also run in the other direction. English, Hindi, or Hinglish. Affordable enough for a student or a family. No hub to assemble.

## Result

The pieces are real products. The sentence is not a product yet.

No consumer Android app in this search does all of these at once: multi-brand TV control without a debug setting, a PC agent that can touch a project file, phone actions, both directions, and one Hinglish request that crosses the TV and the PC.

The remote half is already contested. The assistant half has GitHub prototypes and India-priced phone-plus-PC apps that stop before the TV.

## Closest to the whole idea

| Product | What it actually does | Why it is not the gap |
|---|---|---|
| [JARVIS](https://github.com/AnaaySampat/jarvis) (AnaaySampat, 82 stars, MIT, created 2026-09-25) | Android voice app. Windows companion. Android TV by voice, including a named Netflix episode. "What's on my TV?" uses the screen. Wake-on-LAN. | TV setup is network debugging. Phone control uses an accessibility service. The README says the phone-to-TV handoff still needs an end-to-end device test. Hindi is not claimed. Not a Play listing in this search. |
| [Ronie Go](https://github.com/raunakpatil/smart-glasses-ai-agent) (18 stars, MIT) | One voice session, Hindi / English / Hinglish. Android or Google TV from the phone: apps, shows, exact volume, HDMI. Windows laptop agent opens pages and lays out windows. | Needs Ray-Ban Meta glasses and a cloud model (Gemini by default). Not a remote a family installs from Play. |
| [OpenBridge](https://toskaman.github.io/openbridge/) ([repo](https://github.com/toskaman/openbridge), 8 stars, AGPL-3.0) | Local model. Android TV, Android phone, and Windows PC are in the "verified on hardware" column. You approve each action. It reads the device back. An 8-step workflow composer is implemented. | Other TV brands are "not yet". English and French. The verified table does not include "play this show and save the file". A normal user will not install it. |
| [Atulya-Tantra](https://github.com/atulyaai/Atulya-Tantra) (1 star) | README claims phone, TV, tablet, and PC from one Hindi/English assistant. | A README claim. Not treated as a shipped product. |

[Home Assistant](https://www.home-assistant.io/integrations/androidtv_remote/) can be wired to do the sentence: Android TV Remote, plus a script exposed to Assist, plus `shell_command` on the machine that has the project. Their own page lists the reasons a family bounces off: some Xiaomi sets cannot be turned back on, some TCL sets need Screenless service, Netflix ignores the commands, some sets drop every 15 seconds. Assist has also failed media intents when the Android TV integration does not report playback. Source for that bug: https://github.com/home-assistant/core/issues/140479

## Closest to prototype 0, the remote

These already put a TV and a PC on one phone. None of them is the assistant.

| Product | TV | PC | Notes |
|---|---|---|---|
| [AllRemote](https://t-ct.org/allremote/) | Android TV, Google TV, Samsung, LG, Roku, Fire TV, Chromecast, and IR if the phone has a blaster | Free Python 3 program: touchpad, keyboard, apps, lock, sleep, screenshot, terminal. Finds the TV again after an IP change. No account. | Play package `tct.allremote`. chrome-stats scrape: 134 downloads as of 2026-11-19, version 1.1.3, 5.35 MB, publisher country KE. Renamed from TV Remote in November 2026. Voice on the page is voice search, not a cross-device assistant. |
| [Omni Control](https://play.google.com/store/apps/details?id=technik.pc.mouse) | Samsung, Android TV, Roku, some boxes | Bluetooth mouse and keyboard. Macros. | Play listing updated 2026-10-04. No PC program for files. |
| [AirMouse](https://play.google.com/store/apps/details?id=com.kumarav1nash.airmouse) | Android TV and Google TV as a Bluetooth keyboard | Bluetooth HID for Windows, Mac, Linux. Nothing to install. | Updated 2026-12-09. Blind input. No pairing with a TV protocol, no file actions. |
| [Remote, Mouse & Keyboard Pro](https://apps.apple.com/in/app/remote-mouse-keyboard-pro/id884153085) | Apple TV, Samsung, LG, Roku, Fire TV, Android TV | Mac and Windows helper: screen, screenshots, apps, scripts | Apple-first. India listing shows ₹3,999. |
| [Mando TV](https://mandotv.app/android-tv-remote/) | Android TV and Google TV, from a phone or a Windows PC | The computer is another remote for the TV | Does not control the PC. |
| [Unified Remote](https://www.unifiedremote.com/) | No | Mouse, keyboard, files, media apps, wake | Since 2010. The vendor site says 15M+ downloads. A 2026 review says it does not control the TV itself. |
| [Monect PC Remote](https://play.google.com/store/apps/details?id=com.monect.portable) | An Android TV build of the client | Full PC remote, 10M+ downloads on the Play listing read 2026-10-24 | The TV build is for controlling the computer, not for speaking Samsung or LG's remote protocol. |

## India-priced AI, phone and PC, no TV

| Product | Price on the page read | TV? |
|---|---|---|
| [AIMO](https://aimstudio.co.in/aimi/) | ₹14,999 or $159 once, for Android, Windows, and Chrome. Own API key. UPI. English, Hindi, Hinglish. | Not mentioned. Phone screen assistance and a PC companion. |
| [Coral and Koko](https://coralassistant.com/pricing) | $9.99 a month for the Windows plus Android combo, on the page read. Clipboard, remote PC commands, Gemini Live voice. | Not mentioned. The brief's older "$24.99" figure is not what this page shows. |
| [Jarvis](https://www.getjarvis.us/pricing) | $19, $29, or $49 a month. Desktop app control and "advanced smart home integrations". Needs the internet. | No TV remote is described. |

## Platforms that stay inside a brand

- Samsung Multi Control: one keyboard across a Galaxy phone, a Galaxy Book (2021 or later), and a 2024 Samsung TV or smart monitor, same Samsung account, same Wi-Fi. Source: https://www.samsung.com/us/mobile/connected-experience/
- Apple Continuity: iPhone, Mac, iPad. Source: https://support.apple.com/guide/iphone/intro-to-continuity-iphf5fa30b66/ios
- Microsoft Phone Link: Android or iPhone to Windows for messages, calls, photos, and on some phones the mobile apps. No TV. Source: https://www.microsoft.com/en-us/windows/sync-across-your-devices
- Xiaomi HyperConnect: listed Xiaomi and Redmi TVs for casting and the device center. Other Windows PCs get file transfer and the phone's screen through 小米互联服务, same Xiaomi account. Super Xiaoai cross-device features called out on the page are notifications and photos, and they need HyperOS 4. Source: https://os.mi.com/continuity
- KDE Connect and scrcpy: phone and PC. Not a TV remote protocol.

## What was not counted

- TVWizard (https://tv.djwizard.ai/) would not load. A search snippet described an Android/Google TV bridge for existing AI clients, with Samsung and LG on a roadmap, and a May 2026 launch line. Unconfirmed. Not counted as shipped.
- Hundreds of single-brand remote apps. They are the "phone controls a TV" row, and they do not change the finding.
- Coding-agent remotes (Claude Dispatch and the rest of that search). None of the pages in this pass add a TV.

## Consequence for the plan

Prototype 0 is a remote, a policy engine, and an honest capability list. AllRemote is the product a reviewer will put beside it. The difference worth building is the driver boundary, the tier the UI admits, and staying off ADB and accessibility services.

The sentence in the test above is still the open product, and it is a later phase. The attempts that get closest do it by turning on TV debugging, an accessibility service, a pair of smart glasses, or a hub the user configures. That matches the warning in the brief: the hard work is reliability and device quirks, not the model.
