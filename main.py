#!/usr/bin/env python3
"""captcha: write the chosen one-liner to /output/entry.txt.

The program writes the exact entry text directly to the output file
(no temporary file plus rename), using explicit UTF-8 encoding, then
forces mode 0644 and verifies the written bytes and sha256 before exit.
A post-write mode check guards against a umask or filesystem quirk
silently changing the mode after chmod.
"""

import hashlib
import os
import stat
import sys

TEXT = "I failed the CAPTCHA three times, which is how I learned the robots have already won and I am just a guest here."

EXPECTED_CHARS = 112
EXPECTED_BYTES = 112
EXPECTED_SHA256 = "414cfc38de962df710f38f21e3a0bf95449b7c37e10eb18437b553232f2bf9df"

OUTPUT_PATH = "/output/entry.txt"


def main() -> None:
    if len(TEXT) != EXPECTED_CHARS:
        print(f"ERROR: char count {len(TEXT)} != expected {EXPECTED_CHARS}",
              file=sys.stderr)
        sys.exit(1)

    encoded = TEXT.encode("utf-8")
    if len(encoded) != EXPECTED_BYTES:
        print(f"ERROR: byte count {len(encoded)} != expected {EXPECTED_BYTES}",
              file=sys.stderr)
        sys.exit(1)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(TEXT)

    os.chmod(OUTPUT_PATH, 0o644)

    # Post-write mode check: fail loudly if the mode is not 0644
    # (e.g. a umask or filesystem quirk silently changed it after chmod).
    actual_mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if actual_mode != 0o644:
        print(f"ERROR: output mode {oct(actual_mode)} != expected 0o644",
              file=sys.stderr)
        sys.exit(1)
    if os.path.getsize(OUTPUT_PATH) != EXPECTED_BYTES:
        print(f"ERROR: output size {os.path.getsize(OUTPUT_PATH)} != "
              f"expected {EXPECTED_BYTES} bytes", file=sys.stderr)
        sys.exit(1)

    with open(OUTPUT_PATH, "rb") as f:
        actual = f.read()
    if actual != encoded:
        print("ERROR: output bytes do not match the chosen text",
              file=sys.stderr)
        sys.exit(1)

    digest = hashlib.sha256(actual).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"ERROR: sha256 mismatch: {digest} != {EXPECTED_SHA256}",
              file=sys.stderr)
        sys.exit(1)

    print(f"Wrote {OUTPUT_PATH}: {len(TEXT)} chars, "
          f"sha256 {digest}, mode 0644")


if __name__ == "__main__":
    main()
