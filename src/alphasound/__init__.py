"""
alphasound: Turn text into alpha (binaural beat) audio and play or save it.

Usage:
    alphasound --text "Hello, World"
    alphasound --text "Hello" -o output.wav
    echo "Hello" | alphasound -o hello.wav
"""

from alphasound.io import can_play, play_audio, write_wav
from alphasound.params import Params
from alphasound.synth import synth_alpha_from_text

__all__ = [
    "Params",
    "synth_alpha_from_text",
    "write_wav",
    "play_audio",
    "can_play",
]
__version__ = "0.1.0"
