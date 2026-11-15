# handset

The handset: a handpiece with one button and no screen, linked to one member (`home-projects/requirements.md`, A3 part 3; stage 8). It is not part of the Bun workspace, and the production image does not hold it. The hardware design is `design.md`.

This directory was `~/projects/side-projects/family-phone/` until 2026-11-15. It had no git history.

## The board

LilyGO T-A7608X-S3: an ESP32-S3 and a SIMCom A7608E-H modem (LTE Cat-4, GNSS) on one board. PlatformIO env `T-A7608X-S3`.

## Set up

1. Install PlatformIO Core (CLI) with the official installer, into `~/.platformio/penv/`, and link `pio` into `~/.local/bin/`.
2. Run `./setup.sh`. It clones LilyGO's `LilyGo-Modem-Series` at `a4ca835` into `vendor/`, which git ignores, and applies `lilygo.patch`.
3. The patch sets the default env to `T-A7608X-S3`, builds `examples/HttpsBuiltlnGet`, and sets that example's APN to `ibox.tim.it` (TIM). To build another example, change `src_dir` in `vendor/LilyGo-Modem-Series/platformio.ini`.
4. Flash from `vendor/LilyGo-Modem-Series/` with `pio run -t upload`.
5. Read the board: `python3 scripts/serial_capture.py --port /dev/cu.usbmodem101 --seconds 30 --send AT --send AT+CSQ`. The script needs `pyserial`.

`design.md`, "Bring-up notes", has the rest: the serial port, the interactive monitor, reset and boot.

## Measured

| Date | Check | Result |
|---|---|---|
| 2026-05-25 | The modem registers, and HTTPS works over 4G | TIM, LTE band 3, RSSI 26/31. `HttpsBuiltlnGet` returns 200. Measured at one site |

## Not measured

| Unknown | What it decides |
|---|---|
| Sound through the board: the microphone and the earpiece through the modem's codec, and Opus on the ESP32-S3 | Whether the board can do the handset's first job, a call |
| How the board joins a call. Fairfox carries sound by WebRTC through a relay on Fly (step 0c). `design.md` assumes Opus over a WebSocket. So either the ESP32-S3 runs WebRTC, or the server joins a WebSocket to a WebRTC call | The handset's protocol, and the server's work at stage 8 |
