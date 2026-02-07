"""WAV file I/O and audio playback."""

import os
import uuid
import wave
from typing import Optional

import numpy as np

TMP_DIR = os.path.join(os.path.expanduser("~"), ".tmp")


def get_temp_wav_path() -> str:
    """Return a unique WAV path in ~/.tmp, creating the directory if needed."""
    os.makedirs(TMP_DIR, exist_ok=True)
    return os.path.join(TMP_DIR, f"alphasound_{uuid.uuid4().hex}.wav")

try:
    import sounddevice as sd

    HAS_SD = True
except Exception:
    HAS_SD = False


def write_wav(stereo: np.ndarray, sr: int, path: str) -> None:
    """Write float32 stereo array (shape n, 2) to a 16-bit WAV file."""
    pcm = np.int16(np.clip(stereo, -1.0, 1.0) * 32767)

    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def play_audio(stereo: np.ndarray, sr: int) -> None:
    """Play stereo float32 array using sounddevice. Blocks until finished."""
    if not HAS_SD:
        raise RuntimeError(
            "sounddevice not available. Install with: pip install sounddevice"
        )
    sd.play(stereo, sr)
    sd.wait()


def can_play() -> bool:
    """Return True if sounddevice is available for playback."""
    return HAS_SD
