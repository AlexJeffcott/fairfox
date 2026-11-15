#!/usr/bin/env python3
"""
Capture serial output from the LilyGO board for a fixed duration, optionally
sending a list of lines first. Used by the agent to drive AT/HTTPS smoke tests
non-interactively.

Usage:
  serial_capture.py --port /dev/cu.usbmodem101 --seconds 60
  serial_capture.py --port /dev/cu.usbmodem101 --seconds 5 --send "AT" --send "AT+CSQ"
"""

import argparse
import sys
import time

import serial


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", required=True)
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--seconds", type=float, default=30.0)
    parser.add_argument("--send", action="append", default=[],
                        help="Line to send (CRLF appended). May repeat.")
    parser.add_argument("--send-delay", type=float, default=0.5,
                        help="Seconds to wait between sent lines.")
    args = parser.parse_args()

    with serial.Serial(args.port, args.baud, timeout=0.1) as ser:
        ser.reset_input_buffer()
        for line in args.send:
            ser.write((line + "\r\n").encode())
            ser.flush()
            time.sleep(args.send_delay)

        deadline = time.monotonic() + args.seconds
        buf = bytearray()
        while time.monotonic() < deadline:
            chunk = ser.read(4096)
            if chunk:
                buf.extend(chunk)
                sys.stdout.write(chunk.decode(errors="replace"))
                sys.stdout.flush()
        if not buf:
            print("(no output)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
