"""Synthesize alpha (binaural beat) audio from text."""

import hashlib
from typing import Tuple

import numpy as np

from alphasound.params import Params


def _stable_hash_bytes(text: str) -> bytes:
    return hashlib.sha256(text.encode("utf-8")).digest()


def _map_text_to_settings(text: str, p: Params) -> Tuple[float, float, float]:
    h = _stable_hash_bytes(text)

    # Carrier frequency: map first 2 bytes -> [min_carrier, max_carrier]
    v_car = int.from_bytes(h[0:2], "big") / 65535.0
    carrier = p.min_carrier_hz + v_car * (p.max_carrier_hz - p.min_carrier_hz)

    # Duration: map next 2 bytes -> [min_duration, max_duration], also scale by text length lightly
    v_dur = int.from_bytes(h[2:4], "big") / 65535.0
    dur = p.min_duration_s + v_dur * (p.max_duration_s - p.min_duration_s)
    dur = min(p.max_duration_s, max(p.min_duration_s, dur + 0.08 * len(text)))

    # Volume: map next byte -> [0.65, 0.95] for highly audible playback
    v_vol = h[4] / 255.0
    vol = 0.65 + v_vol * 0.30
    vol = float(np.clip(vol, 0.5, 0.95))

    return float(carrier), float(dur), float(vol)


def _fade_envelope(n: int, sr: int, fade_s: float) -> np.ndarray:
    fade_n = int(sr * fade_s)
    fade_n = min(fade_n, n // 2)

    env = np.ones(n, dtype=np.float32)
    if fade_n > 0:
        ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        env[:fade_n] = ramp
        env[-fade_n:] = ramp[::-1]
    return env


def synth_alpha_from_text(text: str, p: Params) -> np.ndarray:
    """
    Generate stereo binaural (alpha) audio from text.

    Text is hashed to derive carrier frequency, duration, and volume so the same
    text always produces the same sound. Returns float32 stereo array shape (n, 2).
    """
    carrier_hz, duration_s, vol = _map_text_to_settings(text, p)

    sr = p.sample_rate
    n = int(sr * duration_s)
    t = np.arange(n, dtype=np.float32) / sr

    # Binaural: left = carrier, right = carrier + beat
    left = np.sin(2.0 * np.pi * carrier_hz * t)
    right = np.sin(2.0 * np.pi * (carrier_hz + p.beat_hz) * t)

    # Gentle amplitude modulation tied to text hash (adds "texture" but stays subtle)
    h = _stable_hash_bytes(text)
    mod_rate = 0.2 + (h[5] / 255.0) * 0.4
    mod_depth = (h[6] / 255.0) * 0.25
    mod = (1.0 - mod_depth) + mod_depth * (
        0.5 * (1.0 + np.sin(2.0 * np.pi * mod_rate * t))
    )

    env = _fade_envelope(n, sr, p.fade_s)
    left = (left * mod * env * vol).astype(np.float32)
    right = (right * mod * env * vol).astype(np.float32)

    stereo = np.stack([left, right], axis=1)  # shape (n, 2)
    return stereo
