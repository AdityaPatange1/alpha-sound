# alphasound

Turn plain text into an **alpha** audio stimulus (binaural beat @ 10 Hz) and play or save it. The same text always produces the same sound (carrier, duration, and volume are derived from a hash of the text).

## Install

From the project root (for development):

```bash
pip install -e .
```

From PyPI (when published):

```bash
pip install alphasound
```

## Usage

**Play alpha sound from text (and save to default `alpha.wav`):**

```bash
alphasound --text "Hello, World"
```

**Save to a specific file:**

```bash
alphasound --text "Hello, World" -o myfile.wav
```

**Only write WAV, do not play:**

```bash
alphasound --text "Hello" -o out.wav --no-play
```

**Read text from stdin:**

```bash
echo "Hello, World" | alphasound -o hello.wav
```

**Run as a module:**

```bash
python -m alphasound --text "Hello, World" -o hello.wav
```

## Programmatic API

```python
from alphasound import Params, synth_alpha_from_text, write_wav, play_audio

p = Params()
stereo = synth_alpha_from_text("Hello, World", p)
write_wav(stereo, p.sample_rate, "alpha.wav")
play_audio(stereo, p.sample_rate)
```

## Requirements

- Python 3.9+
- numpy
- sounddevice (for playback; optional if you only write WAV files)

## License

MIT
