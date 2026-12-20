"""Transcribe a WhatsApp voice note (or any audio file) to text.

Setup once per session:  pip install --break-system-packages faster-whisper
Usage:  python3 ops/transcribe.py note.ogg          (prints language and text)
        python3 ops/transcribe.py note.b64 --b64     (file holds base64 audio, e.g. from a WhatsApp Web blob)
Works for English and Afrikaans (and most other languages). Uses the 'small' model on CPU.
"""
import base64, subprocess, sys, tempfile, pathlib
import numpy as np


def load(path, is_b64):
    src = pathlib.Path(path)
    if is_b64:
        raw = base64.b64decode(src.read_text().split(",")[-1])
        tmp = pathlib.Path(tempfile.mkdtemp()) / "in.audio"
        tmp.write_bytes(raw)
        src = tmp
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src), "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def main():
    from faster_whisper import WhisperModel
    audio = load(sys.argv[1], "--b64" in sys.argv)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, info = model.transcribe(audio, beam_size=5)
    text = " ".join(s.text.strip() for s in segs)
    print(f"[{info.language}, {info.duration:.0f}s] {text}")


if __name__ == "__main__":
    main()
