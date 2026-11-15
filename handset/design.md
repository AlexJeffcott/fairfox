# Handset design

The handset sections of `eal`'s `docs/family-phone.md` at `2a6fb3e` (2026-09-19), copied as they were. The whole document: https://github.com/AlexJeffcott/eal/blob/2a6fb3e/docs/family-phone.md

Left out: the server, the PWAs, the phased plan and the agent boundary. `eal` built those, and `home-projects/requirements.md` A3 replaces them for Fairfox. The largest change: Fairfox carries the sound of a call by WebRTC, with a relay on Fly, and not as Opus frames over a WebSocket, which is what the sections below assume. Where this file and A3 disagree, A3 holds.

## Aesthetic brief

"An 80s handset that had its cord cut when it got superpowers."

- Read as ordinary at a glance. Familiar curves, familiar speaker and mic clusters, substantial weight, satin-finish plastic.
- The cord scar is preserved, not smoothed out. A single LED lives inside the former cord exit and glows with state (breathing = message waiting, flashing = ringing, dark = idle, etc.). The "superpowers" are literally glowing out of the wound where the cord used to be.
- One subtle modern material cue at most (brushed metal ring around the button, say). No more.
- Colour per family member from the 80s palette (mint green, harvest gold, burnt orange, cream, beige).

## What it does

In priority order:

1. **Voice calls between family members.** Primary path is VoIP over cellular data to the home server. Audio quality is critical.
2. **Press-and-hold to talk to the agent.** Agent is another contact in the directory. Audio goes through the same VoIP path.
3. **Incoming calls from outside the family** (landline, PSTN). Via a VoIP trunk (Twilio, Voxbone, or similar) terminated at the server, which then rings the handset over the same WebSocket audio relay as any other call. The handset modem itself never handles voice.
4. **GPS location reporting.** Passive. Handset posts coordinates to the server every N minutes. Queues locally when out of coverage, flushes on reconnect.
5. **Agent-initiated calls.** The agent can ring any family member to deliver task results, reminders, messages. Per-user config.

## What it doesn't do

No SMS. No web browser. No maps. No contact list. No tethering. No keypad. No text input. No Bluetooth accessories. No app store. No screen.

## Input: one button, four gestures

State-dependent behaviour on a single physical button:

- **Single press, idle** → dial spouse
- **Double press, idle** → dial child
- **Long press, idle** → record audio to agent; release to send
- **Any press, ringing** → answer
- **Any press, in call** → hang up

Single/double/hold is reliably distinguishable by feel. Feedback channels: one status LED (cord scar), vibration motor, short audio tones through the earpiece.

## Form factor

Modelled on the handpiece of an early-80s home telephone. ~200×40×35mm, gentle curve, speaker at one end and mic at the other, button on the concave inside where fingers fall naturally. Same chassis for every family member, different colour.

Material: plastic or wood, not metal (metal blocks antennas). A turned walnut handset with brass button bezels is the aesthetic target; a 3D-printed PLA prototype is fine for v0.

Internal volume is generous enough for a 3000–5000 mAh battery, two well-placed antennas (cellular + GNSS), real earpiece and mic drivers, and a chunky tactile button with deep travel.

## Hardware sketch (handset)

Not a BOM yet:

- **Cellular + GNSS module**: SIMCom A7608E-H (LTE Cat-4, EMEA bands, with GNSS). Primary use is 4G data for the WebSocket audio relay.
- **MCU**: ESP32-S3-WROOM-1.
- **Breadboard platform for v0**: LilyGO T-A7608X-S3 (ESP32-S3 + A7608E-H on one PCB). Already in hand. LilyGO's example repo for this board is vendored at `vendor/LilyGo-Modem-Series/`; the PlatformIO env is `T-A7608X-S3`.
- **Audio**: analog earpiece + mic path through the modem's codec for echo cancellation and noise suppression. MCU handles Opus encode/decode and streams over WebSocket.
- **Power**: 3000–5000 mAh LiPo + TP4056 charge controller. Target multi-day standby.
- **Antennas**: external for prototyping, internal once the enclosure is designed.
- **Indicator**: one LED in the cord scar.

### VoLTE is out of scope

The handset uses its cellular modem only for 4G *data*. All voice — family calls, agent, inbound PSTN — goes over the WebSocket audio relay. VoLTE (the carrier-certified voice path over LTE) is explicitly not supported.

Why: VoLTE on hobbyist modem modules in Italy is a certification and carrier-quirks minefield that has killed similar projects. Avoiding it entirely removes the biggest single risk from the build.

Future: if VoLTE support in mainstream modules gets meaningfully easier (better carrier whitelisting, better open-source IMS stacks, better module firmware), it could be added later as a fallback path for receiving PSTN calls when the server is unreachable. Not planned.

## Bring-up notes

What's known about working on the board, captured as we go.

- **Toolchain.** PlatformIO Core (CLI) installed via the official installer into `~/.platformio/penv/`, with `pio` symlinked into `~/.local/bin/`. No Arduino IDE, no Homebrew.
- **Vendored upstream.** LilyGO's `LilyGo-Modem-Series` repo lives at `vendor/LilyGo-Modem-Series/`. Two edits to its `platformio.ini`: `default_envs = T-A7608X-S3`, and `src_dir` pointed at whichever example we're flashing.
- **APN.** TIM data APN is `ibox.tim.it`. The LilyGO HTTPS examples leave `NETWORK_APN` undefined, which auto-attaches but then fails HTTP with `+HTTPACTION: <n>,714,0` ("network not opened"). Always set the APN explicitly before any HTTP work.
- **Serial port.** The ESP32-S3 native USB-JTAG enumerates as `/dev/cu.usbmodem101` (VID:PID `303A:1001`). No external USB-UART adapter needed.
- **Driving the board non-interactively.** `scripts/serial_capture.py` opens the port, optionally sends a list of AT-style lines with CRLF, and streams output for a fixed window. Used in place of an interactive `pio device monitor` so the dev loop is: flash → capture → read → edit → repeat, without a human in the loop. Example: `python scripts/serial_capture.py --port /dev/cu.usbmodem101 --seconds 30 --send "AT" --send "AT+CSQ"`.
- **Interactive monitor (when a human is at the keyboard).** `pio device monitor -p /dev/cu.usbmodem101 -b 115200 --echo --eol CRLF --filter send_on_enter`. The defaults (no echo, no line buffering) feel broken.
- **Reset vs boot.** Two tactile buttons near the USB-C. `RST` reboots and re-runs the sketch; `BOOT` only matters when held during reset (download mode). The ATdebug sketch waits 5 seconds at boot for the serial console to attach, so give it ~6 s before typing.

## Deferred questions

- **Cradles.** One per home, Wi-Fi, charge + detect dock + ring loudly + physical DND switch + voicemail when handset is docked. Not v0.
- **Agent proactivity policy.** Concrete defaults for when agent rings vs queues a message.
- **Ring style.** Vibration only / + tone / + spoken "call from X".
- **Battery target.** Every-night charging vs multi-day.
- **Provisioning model** for handsets (burned-in device token, almost certainly).
- **Son's agent access.** Disabled now, unlockable later with per-age tool scope.

## Still open

- Exact button placement and tactile shape
- Authentication and key storage on the ESP32
- What the agent's initial tool surface looks like
- Whether spouse/son handsets are built at the same time or AJT's first
