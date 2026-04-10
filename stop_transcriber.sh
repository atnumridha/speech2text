#!/bin/bash
# Stop any running transcriber and restore audio output
# Usage: ./stop_transcriber.sh

echo "Stopping transcriber..."
pkill -f "system_audio_transcriber.py" 2>/dev/null

if command -v SwitchAudioSource &>/dev/null; then
    SwitchAudioSource -s "MacBook Air Speakers" -t output 2>/dev/null
    echo "Audio output restored to MacBook Air Speakers"
fi

echo "Done."
