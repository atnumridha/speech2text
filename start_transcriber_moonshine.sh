#!/bin/bash
# Start transcription using Moonshine engine (lower latency)
#
# Usage:
#   ./start_transcriber_moonshine.sh                # capture from microphone (default)
#   ./start_transcriber_moonshine.sh --system       # capture system audio (BlackHole)
#   ./start_transcriber_moonshine.sh [extra args]

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

USE_SYSTEM=false
EXTRA_ARGS=()

for arg in "$@"; do
    if [ "$arg" = "--system" ]; then
        USE_SYSTEM=true
    else
        EXTRA_ARGS+=("$arg")
    fi
done

if [ "$USE_SYSTEM" = true ]; then
    echo "Mode: System audio capture (BlackHole)"
    if command -v SwitchAudioSource &>/dev/null; then
        SwitchAudioSource -s "Multi-Output Device" -t output 2>/dev/null
        echo "Audio output switched to Multi-Output Device"
    else
        echo "WARNING: switchaudio-osx not installed. Run: brew install switchaudio-osx"
    fi
else
    echo "Mode: Microphone capture (default)"
    MIC_DEVICE=$(python3 -c "
import sounddevice as sd
for i, d in enumerate(sd.query_devices()):
    if d['max_input_channels'] > 0 and 'macbook' in d['name'].lower() and 'mic' in d['name'].lower():
        print(i); break
" 2>/dev/null)
    if [ -n "$MIC_DEVICE" ]; then
        EXTRA_ARGS+=("--device" "$MIC_DEVICE")
    fi
fi

echo ""
python3 "$SCRIPT_DIR/system_audio_transcriber.py" --engine moonshine "${EXTRA_ARGS[@]}"

if [ "$USE_SYSTEM" = true ] && command -v SwitchAudioSource &>/dev/null; then
    SwitchAudioSource -s "MacBook Air Speakers" -t output 2>/dev/null
    echo "Audio output restored to MacBook Air Speakers"
fi
