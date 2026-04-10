#!/usr/bin/env python3
"""Create a Multi-Output Device combining speakers + BlackHole on macOS."""

import subprocess
import sys


def run():
    script = '''
    tell application "Audio MIDI Setup" to activate
    delay 1
    '''
    print("Opening Audio MIDI Setup...")
    print()
    print("=" * 55)
    print("  MANUAL STEPS (takes 30 seconds):")
    print("=" * 55)
    print()
    print("  1. Click the [+] button at the BOTTOM-LEFT corner")
    print('  2. Select "Create Multi-Output Device"')
    print('  3. In the right panel, CHECK BOTH:')
    print('       [x] MacBook Air Speakers')
    print('       [x] BlackHole 2ch')
    print()
    print("  4. Then go to:")
    print('       System Settings > Sound > Output')
    print('       Select "Multi-Output Device"')
    print()
    print("=" * 55)
    print()

    subprocess.run(["open", "/Applications/Utilities/Audio MIDI Setup.app"])


if __name__ == "__main__":
    run()
