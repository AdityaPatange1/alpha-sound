"""Synthesis parameters for alpha (binaural) sound generation."""

from dataclasses import dataclass


@dataclass
class Params:
    """Parameters for alpha binaural stimulus synthesis."""

    sample_rate: int = 44100
    beat_hz: float = 10.0  # alpha-ish
    min_duration_s: float = 5.0
    max_duration_s: float = 20.0
    min_carrier_hz: float = 160.0  # comfortable range for many headphones
    max_carrier_hz: float = 240.0
    base_volume: float = 0.25
    fade_s: float = 0.5
    out_wav: str = "alpha.wav"
