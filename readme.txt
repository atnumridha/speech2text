================================================================================
  System Audio-to-Text Transcriber — Setup Guide
================================================================================

Captures all system audio (calls, videos, music) on macOS and transcribes it
in real-time using local AI (no cloud). Two engines available:

  1. Whisper  (faster-whisper) — chunk-based, multi-language auto-detect
  2. Moonshine (moonshine-voice) — true streaming, lower latency, higher accuracy

Tools used (all free & open-source):
  - BlackHole 2ch     : virtual audio driver that captures system audio
  - faster-whisper    : CTranslate2-optimized Whisper (runs locally on CPU)
  - moonshine-voice   : streaming ASR, faster than Whisper, beats Whisper Large v3
  - sounddevice       : Python audio capture via PortAudio
  - switchaudio-osx   : CLI tool to switch macOS audio output devices


================================================================================
  STEP 1 — Install System Dependencies
================================================================================

  brew install blackhole-2ch
  brew install switchaudio-osx

  After installing BlackHole, restart CoreAudio so macOS detects the driver:

  sudo killall coreaudiod

  Verify BlackHole appears:

  python system_audio_transcriber.py --list-devices

  You should see "BlackHole 2ch" in the list.

  NOTE: If BlackHole still doesn't appear, reboot the Mac.


================================================================================
  STEP 2 — Create Multi-Output Device
================================================================================

  macOS doesn't allow apps to capture system output audio directly.
  You need a Multi-Output Device that sends audio to BOTH your speakers
  AND BlackHole simultaneously.

  1. Open Audio MIDI Setup:
       open "/System/Applications/Utilities/Audio MIDI Setup.app"

  2. Click the "+" button at the bottom-left corner

  3. Select "Create Multi-Output Device"

  4. In the right panel, check BOTH:
       [x] MacBook Air Speakers  (or your headphones/external speakers)
       [x] BlackHole 2ch

  This only needs to be done once — the device persists across reboots.


================================================================================
  STEP 3 — Switch Audio Output
================================================================================

  Before transcribing, switch your system audio output to the Multi-Output
  Device so audio flows through BlackHole:

  SwitchAudioSource -s "Multi-Output Device" -t output

  To verify:

  SwitchAudioSource -c -t output
  # Should print: Multi-Output Device

  To switch back to normal speakers when done:

  SwitchAudioSource -s "MacBook Air Speakers" -t output


================================================================================
  STEP 4 — Install Python Dependencies
================================================================================

  For Whisper engine (default):

  pip install -r requirements-transcriber.txt

  For Moonshine engine (recommended for real-time):

  pip install moonshine-voice

  Pre-download models so they work offline:

  # Whisper small model (~460MB)
  python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"

  # Moonshine english model (auto-downloads best available)
  python -m moonshine_voice.download --language en

  Cache locations:
    Whisper:   ~/.cache/huggingface/hub/
    Moonshine: ~/Library/Caches/moonshine_voice/


================================================================================
  STEP 5 — Run the Transcriber
================================================================================

  --- Using Whisper (default) ---

  python system_audio_transcriber.py
  python system_audio_transcriber.py --model medium --chunk-duration 15
  python system_audio_transcriber.py --language en --output meeting.txt

  --- Using Moonshine (recommended) ---

  python system_audio_transcriber.py --engine moonshine
  python system_audio_transcriber.py --engine moonshine --language en

  Common options for both engines:

  python system_audio_transcriber.py --device 2                 # pick device
  python system_audio_transcriber.py --output meeting.txt       # custom file
  python system_audio_transcriber.py --list-devices             # show devices

  Press Ctrl+C to stop. Output is saved to transcription_<timestamp>.txt


================================================================================
  QUICK START (copy-paste for a fresh machine)
================================================================================

  # 1. Install system tools
  brew install blackhole-2ch switchaudio-osx
  sudo killall coreaudiod

  # 2. Create Multi-Output Device (one-time, manual step)
  open "/System/Applications/Utilities/Audio MIDI Setup.app"
  #    -> Click "+"  -> "Create Multi-Output Device"
  #    -> Check: speakers + BlackHole 2ch

  # 3. Install Python deps & pre-download models
  pip install -r requirements-transcriber.txt
  pip install moonshine-voice
  python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
  python -m moonshine_voice.download --language en

  # 4. Switch audio output and start transcribing
  SwitchAudioSource -s "Multi-Output Device" -t output

  # Using Whisper:
  python system_audio_transcriber.py

  # Using Moonshine (faster, better accuracy):
  python system_audio_transcriber.py --engine moonshine

  # 5. When done, switch audio back
  SwitchAudioSource -s "MacBook Air Speakers" -t output


================================================================================
  ENGINE COMPARISON
================================================================================

  Feature             Whisper                  Moonshine
  -------             -------                  ---------
  Approach            Chunk-based (10s)        True streaming (event-based)
  Latency             ~10s delay               <500ms delay
  Best accuracy       large-v3 (7.44% WER)     Medium Streaming (6.65% WER)
  Multi-language      Auto-detect per chunk    Per-model (en, es, ja, ko, etc.)
  CPU performance     Moderate                 5-10x faster than Whisper
  Model download      Auto on first run        python -m moonshine_voice.download


================================================================================
  WHISPER MODELS
================================================================================

  Model       Size      Speed       Accuracy    Best for
  -----       ----      -----       --------    --------
  tiny        ~75MB     Fastest     Low         Quick drafts, testing
  base        ~150MB    Fast        Medium      Low-resource machines
  small       ~460MB    Moderate    Good        Default — good balance (recommended)
  medium      ~1.5GB    Slow        High        Important meetings
  large-v3    ~3GB      Slowest     Highest     Critical transcription


================================================================================
  MOONSHINE MODELS (auto-selected per language)
================================================================================

  Language    Architecture       Params       WER/CER     Latency (MacBook)
  --------    ------------       ------       -------     -----------------
  English     Medium Streaming   245M         6.65%       107ms
  English     Small Streaming    123M         7.84%       73ms
  English     Tiny Streaming     34M          12.00%      34ms
  English     Base               58M          10.07%      --
  Spanish     Base               58M          4.33%       --
  Japanese    Base               58M          13.62%      --
  Korean      Tiny               26M          6.46%       --
  Arabic      Base               58M          5.63%       --
  Vietnamese  Base               58M          8.82%       --
  Ukrainian   Base               58M          14.55%      --
  Mandarin    Base               58M          25.76%      --

  Moonshine auto-downloads the best model for your chosen language.


================================================================================
  TROUBLESHOOTING
================================================================================

  Problem: BlackHole not in device list
  Fix:     sudo killall coreaudiod    (or reboot)

  Problem: Script runs but no text appears
  Fix:     Your audio output is NOT set to Multi-Output Device.
           Run: SwitchAudioSource -s "Multi-Output Device" -t output

  Problem: "No input audio devices found"
  Fix:     Run --list-devices, pick a device index, pass with --device <idx>

  Problem: Transcription is inaccurate (whisper)
  Fix:     Use a larger model: --model medium
           Use longer chunks: --chunk-duration 15
           Force language: --language en
           Or switch to moonshine: --engine moonshine

  Problem: moonshine-voice not found
  Fix:     pip install moonshine-voice

  Problem: Volume slider missing after switching to Multi-Output Device
  Note:    This is normal — macOS doesn't show volume for aggregate devices.
           Use the volume keys, they still work.

  Problem: launchctl kickstart blocked by SIP
  Fix:     Use "sudo killall coreaudiod" instead.
