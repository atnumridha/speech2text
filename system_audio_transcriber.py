#!/usr/bin/env python3
"""
System Audio-to-Text Transcriber

Captures system audio via BlackHole (macOS virtual audio driver) and
transcribes in real-time using either:
  - Whisper (faster-whisper, chunk-based)
  - Moonshine (moonshine-voice, true streaming with event-based output)

Outputs timestamped plain text for downstream agents or document generation.

Prerequisites:
  1. brew install blackhole-2ch switchaudio-osx
  2. Create a Multi-Output Device in Audio MIDI Setup
  3. SwitchAudioSource -s "Multi-Output Device" -t output
  4. pip install -r requirements-transcriber.txt
"""

import argparse
import datetime
import signal
import sys
import threading
import time

import numpy as np
import sounddevice as sd

SAMPLE_RATE = 16000
CHANNELS = 1
SILENCE_THRESHOLD = 0.005

VIRTUAL_AUDIO_KEYWORDS = ["blackhole", "black hole"]
APP_AUDIO_KEYWORDS = ["teams audio", "zoom audio", "loopback", "soundflower", "virtual"]


def find_best_input_device() -> tuple[int, str]:
    """Auto-detect the best audio input device.

    Priority: virtual drivers > app audio > system default > first available.
    """
    devices = sd.query_devices()
    input_devices = [(i, d) for i, d in enumerate(devices) if d["max_input_channels"] > 0]

    for idx, dev in input_devices:
        if any(kw in dev["name"].lower() for kw in VIRTUAL_AUDIO_KEYWORDS):
            return idx, "virtual audio driver"

    for idx, dev in input_devices:
        if any(kw in dev["name"].lower() for kw in APP_AUDIO_KEYWORDS):
            return idx, "app audio device"

    default = sd.default.device[0]
    if default is not None and default >= 0:
        return int(default), "system default input"

    if input_devices:
        return input_devices[0][0], "first available input"

    return -1, "none"


def list_input_devices():
    devices = sd.query_devices()
    print("\nAvailable input devices:")
    print("-" * 60)
    for idx, dev in enumerate(devices):
        if dev["max_input_channels"] > 0:
            tags = []
            name_lower = dev["name"].lower()
            if any(kw in name_lower for kw in VIRTUAL_AUDIO_KEYWORDS):
                tags.append("virtual")
            if any(kw in name_lower for kw in APP_AUDIO_KEYWORDS):
                tags.append("app-audio")
            tag_str = f" <-- {', '.join(tags)}" if tags else ""
            print(f"  [{idx}] {dev['name']} (channels: {dev['max_input_channels']}){tag_str}")
    print("-" * 60)


def format_timestamp(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def is_silent(audio: np.ndarray, threshold: float = SILENCE_THRESHOLD) -> bool:
    return float(np.max(np.abs(audio))) < threshold


def resolve_device(device: int | str | None) -> int:
    """Resolve audio input device index with smart auto-detection."""
    if device is not None:
        if isinstance(device, str) and device.isdigit():
            device = int(device)
        dev_info = sd.query_devices(device)
        print(f"Selected device: [{device}] {dev_info['name']} (user-specified)")
        list_input_devices()
        print(f"  Tip: override with --device <index>\n")
        return device

    idx, reason = find_best_input_device()
    if idx < 0:
        list_input_devices()
        print("\nERROR: No input audio devices found.")
        sys.exit(1)

    dev_info = sd.query_devices(idx)
    print(f"Auto-selected device: [{idx}] {dev_info['name']} ({reason})")
    list_input_devices()
    print(f"  Tip: override with --device <index>\n")
    return idx


# ---------------------------------------------------------------------------
# Whisper engine
# ---------------------------------------------------------------------------

class WhisperTranscriber:
    """Chunk-based transcription using faster-whisper."""

    def __init__(self, model_size, chunk_duration, output_path, device_index, language):
        self.model_size = model_size
        self.chunk_duration = chunk_duration
        self.output_path = output_path
        self.device_index = device_index
        self.language = language

        self._audio_buffer: list[np.ndarray] = []
        self._buffer_lock = threading.Lock()
        self._running = False
        self._total_samples = 0

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"[audio warning] {status}", file=sys.stderr)
        with self._buffer_lock:
            self._audio_buffer.append(indata.copy())

    def _drain_buffer(self):
        with self._buffer_lock:
            if not self._audio_buffer:
                return None
            chunk = np.concatenate(self._audio_buffer, axis=0).flatten()
            self._audio_buffer.clear()
        return chunk

    def run(self):
        from faster_whisper import WhisperModel

        print(f"Loading whisper model '{self.model_size}'...")
        model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
        print("Model loaded.\n")

        self._running = True
        lang_label = self.language or "auto-detect"

        print(f"Engine: whisper ({self.model_size})")
        print(f"Output file: {self.output_path}")
        print("Streaming transcription... Press Ctrl+C to stop.\n", flush=True)

        with open(self.output_path, "a", encoding="utf-8") as out:
            out.write("=== System Audio Transcription ===\n")
            out.write(f"Started: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            out.write(f"Engine: whisper | Model: {self.model_size} | Chunk: {self.chunk_duration}s | Language: {lang_label}\n")
            out.write("=" * 50 + "\n\n")
            out.flush()

            stream = sd.InputStream(
                samplerate=SAMPLE_RATE, channels=CHANNELS, dtype="float32",
                device=self.device_index, callback=self._audio_callback,
            )
            stream.start()

            try:
                while self._running:
                    time.sleep(self.chunk_duration)
                    chunk = self._drain_buffer()

                    if chunk is None or len(chunk) == 0:
                        self._total_samples += int(self.chunk_duration * SAMPLE_RATE)
                        continue
                    if is_silent(chunk):
                        self._total_samples += len(chunk)
                        continue

                    chunk_start = self._total_samples / SAMPLE_RATE
                    self._total_samples += len(chunk)

                    try:
                        segments, info = model.transcribe(
                            chunk, beam_size=5, language=self.language,
                            vad_filter=True,
                            vad_parameters=dict(min_silence_duration_ms=300, speech_pad_ms=200),
                            condition_on_previous_text=True, no_speech_threshold=0.6,
                        )
                        detected_lang = info.language or "??"
                        for seg in segments:
                            text = seg.text.strip()
                            if not text:
                                continue
                            ts0 = format_timestamp(chunk_start + seg.start)
                            ts1 = format_timestamp(chunk_start + seg.end)
                            show_lang = self.language is None and detected_lang != "en"
                            prefix = f"[{detected_lang}] " if show_lang else ""
                            line = f"[{ts0} - {ts1}] {prefix}{text}"
                            print(line, flush=True)
                            out.write(line + "\n")
                            out.flush()
                    except Exception as e:
                        print(f"[transcription error] {e}", file=sys.stderr)

            except KeyboardInterrupt:
                pass
            finally:
                stream.stop()
                stream.close()
                total_sec = self._total_samples / SAMPLE_RATE
                footer = (
                    f"\n{'=' * 50}\n"
                    f"Ended: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Total duration: {format_timestamp(total_sec)}\n"
                )
                out.write(footer)
                out.flush()
                print(footer)
                print(f"Transcription saved to: {self.output_path}")

    def stop(self):
        self._running = False


# ---------------------------------------------------------------------------
# Moonshine engine
# ---------------------------------------------------------------------------

def _load_moonshine_model(language: str):
    """Download (if needed) and return (model_path, model_arch_enum)."""
    from moonshine_voice import get_model_for_language, model_arch_to_string

    print(f"Loading moonshine model for '{language}' (downloads on first run)...")
    model_path, model_arch = get_model_for_language(language)
    print(f"Model: {model_arch_to_string(model_arch)} at {model_path}\n")
    return model_path, model_arch


class MoonshineTranscriber:
    """True streaming transcription using moonshine-voice with event callbacks."""

    def __init__(self, output_path, device_index, language):
        self.output_path = output_path
        self.device_index = device_index
        self.language = language or "en"

        self._audio_buffer: list[np.ndarray] = []
        self._buffer_lock = threading.Lock()
        self._running = False
        self._session_start = None

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"[audio warning] {status}", file=sys.stderr)
        with self._buffer_lock:
            self._audio_buffer.append(indata.copy())

    def _drain_buffer(self):
        with self._buffer_lock:
            if not self._audio_buffer:
                return None
            chunk = np.concatenate(self._audio_buffer, axis=0).flatten()
            self._audio_buffer.clear()
        return chunk

    def run(self):
        try:
            from moonshine_voice import Transcriber, TranscriptEventListener
        except ImportError:
            print(
                "ERROR: moonshine-voice is not installed.\n"
                "  Install it with:  pip install moonshine-voice\n"
                "  Then re-run the script with --engine moonshine",
                file=sys.stderr,
            )
            sys.exit(1)

        model_path, model_arch = _load_moonshine_model(self.language)

        self._running = True
        self._session_start = time.time()

        print(f"Engine: moonshine (streaming, language={self.language})")
        print(f"Output file: {self.output_path}")
        print("Streaming transcription... Press Ctrl+C to stop.\n", flush=True)

        out_file = open(self.output_path, "a", encoding="utf-8")
        out_file.write("=== System Audio Transcription ===\n")
        out_file.write(f"Started: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        out_file.write(f"Engine: moonshine | Language: {self.language}\n")
        out_file.write("=" * 50 + "\n\n")
        out_file.flush()

        session_start = self._session_start

        class OutputListener(TranscriptEventListener):
            """Writes completed lines to terminal and file."""

            def on_line_text_changed(self, event):
                sys.stdout.write(f"\r  >> {event.line.text}   ")
                sys.stdout.flush()

            def on_line_completed(self, event):
                elapsed = time.time() - session_start
                ts = format_timestamp(elapsed)
                dur = format_timestamp(event.line.duration) if event.line.duration else "?"
                text = event.line.text.strip()
                if not text:
                    return
                line = f"[{ts}] {text}"
                sys.stdout.write(f"\r{line}\n")
                sys.stdout.flush()
                out_file.write(line + "\n")
                out_file.flush()

        moon = Transcriber(model_path=model_path, model_arch=model_arch)
        moon.add_listener(OutputListener())
        moon.start()

        audio_stream = sd.InputStream(
            samplerate=SAMPLE_RATE, channels=CHANNELS, dtype="float32",
            device=self.device_index, callback=self._audio_callback,
        )
        audio_stream.start()

        try:
            while self._running:
                time.sleep(0.1)
                chunk = self._drain_buffer()
                if chunk is not None and len(chunk) > 0:
                    moon.add_audio(chunk, SAMPLE_RATE)
        except KeyboardInterrupt:
            pass
        finally:
            audio_stream.stop()
            audio_stream.close()
            moon.stop()

            elapsed = time.time() - self._session_start
            footer = (
                f"\n{'=' * 50}\n"
                f"Ended: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Total duration: {format_timestamp(elapsed)}\n"
            )
            out_file.write(footer)
            out_file.flush()
            out_file.close()
            print(footer)
            print(f"Transcription saved to: {self.output_path}")

    def stop(self):
        self._running = False


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Capture system audio and transcribe in real-time.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Engines:\n"
            "  whisper    — chunk-based via faster-whisper (default)\n"
            "  moonshine  — true streaming via moonshine-voice (lower latency)\n"
            "\n"
            "Prerequisites:\n"
            "  1. brew install blackhole-2ch switchaudio-osx\n"
            "  2. Create Multi-Output Device in Audio MIDI Setup\n"
            "  3. SwitchAudioSource -s 'Multi-Output Device' -t output\n"
            "  4. pip install -r requirements-transcriber.txt\n"
            "  5. For moonshine: pip install moonshine-voice\n"
            "\n"
            "Examples:\n"
            "  %(prog)s                                       # whisper, small model\n"
            "  %(prog)s --engine moonshine                    # moonshine streaming\n"
            "  %(prog)s --engine moonshine --language en      # moonshine english\n"
            "  %(prog)s --model medium --chunk-duration 15    # whisper, larger model\n"
            "  %(prog)s --list-devices                        # show input devices\n"
        ),
    )
    parser.add_argument(
        "--engine",
        default="whisper",
        choices=["whisper", "moonshine"],
        help="Transcription engine (default: whisper).",
    )
    parser.add_argument(
        "--model",
        default="small",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="Whisper model size (default: small). Ignored when engine=moonshine.",
    )
    parser.add_argument(
        "--chunk-duration",
        type=float,
        default=10.0,
        help="Seconds per audio chunk for whisper (default: 10). Ignored for moonshine.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output text file path (default: transcription_<timestamp>.txt).",
    )
    parser.add_argument(
        "--device",
        default=None,
        help="Audio input device index (default: auto-detect best available).",
    )
    parser.add_argument(
        "--language",
        default="en",
        help="Language code, e.g. 'en', 'es', 'ja' (default: en).",
    )
    parser.add_argument(
        "--list-devices",
        action="store_true",
        help="List available audio input devices and exit.",
    )

    args = parser.parse_args()

    if args.list_devices:
        list_input_devices()
        sys.exit(0)

    device_index = resolve_device(args.device)
    output_path = args.output or f"transcription_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    if args.engine == "moonshine":
        transcriber = MoonshineTranscriber(
            output_path=output_path,
            device_index=device_index,
            language=args.language,
        )
    else:
        transcriber = WhisperTranscriber(
            model_size=args.model,
            chunk_duration=args.chunk_duration,
            output_path=output_path,
            device_index=device_index,
            language=args.language,
        )

    def handle_signal(signum, frame):
        print("\nStopping transcription...")
        transcriber.stop()

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    transcriber.run()


if __name__ == "__main__":
    main()
