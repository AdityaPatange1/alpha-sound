# alphasound 🐬

**Deterministic alpha-range binaural beat synthesis from text.** Turn any string into a reproducible stereo audio stimulus (10 Hz binaural beat in the alpha band) for research, prototyping, or self-experimentation. The same text always yields the same sound.

With `alphasound` you can program the nervous system to rely on auditory feedback for improving performance, health, wellbeing, understanding and neuroreceptivity in daily life. By programming the text as sounds, your body consumes and absorbs the signals present in the waves emitted by the textual sound to train new behaviours using Mindfulness Technique called Hear Flow from The Unified Mindfulness (UM) System by Shinzen Young. This extends upon his team's work on Ultrasound Systems to help people experience advanced meditative states using Mindfulness and Sound Engineering.

---

## Table of contents

- [Neuroscience background.](#neuroscience-background)
- [How alphasound works.](#how-alphasound-works)
- [Installation.](#installation)
- [Usage.](#usage)
- [Programmatic API.](#programmatic-api)
- [Parameters and customization.](#parameters-and-customization)
- [Requirements.](#requirements)
- [Disclaimer.](#disclaimer)
- [References.](#references)
- [License.](#license)

---

## Neuroscience background

### Alpha rhythms

**Alpha rhythms** are neural oscillations in the **8–12 Hz** range, most prominent over occipital cortex when a person is relaxed with eyes closed (Berger, 1929). They are associated with:

- Relaxed wakefulness and reduced visual processing.
- Idling or “standby” states of visual cortex.
- Modulations in attention and alertness.

Alpha is one of the classic EEG bands (delta, theta, alpha, beta, gamma) and is widely used in basic and applied research (e.g., neurofeedback, brain–computer interfaces, and studies of attention).

### Binaural beats

**Binaural beats** are a perceptual phenomenon that occurs when each ear receives a **slightly different pure tone** and the brain perceives a third, “beat” tone at the **difference** frequency (Oster, 1973).

- **Example:** 200 Hz in the left ear and 210 Hz in the right ear → perception of a **10 Hz** beat.
- They require **stereo headphones** (or separate left/right speakers); they do not occur when both tones are mixed and played from a single channel.
- The perceived beat is thought to arise from phase-based processing in the brainstem (inferior colliculus) and possibly cortical mechanisms.

### Alpha and binaural beats

Presenting a **10 Hz binaural beat** (i.e., in the alpha band) is sometimes used in:

- **Auditory entrainment** studies, on the idea that rhythmic auditory input may influence ongoing brain rhythms (frequency-following response).
- **Self-experimentation** and wellness apps (relaxation, focus). Evidence for strong or specific cognitive/health effects is mixed and context-dependent.

The module `alphasound` does **not** make therapeutic or medical claims. It is a tool to generate **precise, reproducible alpha-range binaural stimuli** keyed to text, suitable for prototyping, art, or controlled experiments.

---

## How alphasound works

1. **Beat frequency**  
   A fixed **10 Hz** binaural beat is used (alpha band). The left channel is a pure sine at a **carrier frequency** \(f\); the right channel is a pure sine at \(f + 10\) Hz. The perceived beat is therefore 10 Hz.

2. **Carrier frequency**  
   The carrier is in the **160–240 Hz** range (low audible tone, comfortable on headphones). The exact value is **deterministically derived from the input text** via a SHA-256 hash, so the same text always gives the same carrier.

3. **Duration and level**  
   Duration (about 5–20 s) and volume (about 0.5–0.95) are also derived from the text hash, with a small dependence on text length for duration. This keeps the stimulus **reproducible** and **unique per string**.

4. **Shaping**
   - **Fade in/out** (default 0.5 s) to avoid clicks.
   - **Light amplitude modulation** (slow, low depth) driven by the same hash, adding a slight texture while keeping the stimulus mostly a steady binaural beat.

5. **Output**  
   Stereo float32 at 44.1 kHz, suitable for writing WAV files or real-time playback. When you don’t pass `-o`, a **temporary file** in `~/.tmp` is used for playback and then **deleted**; no file is left in the current or package directory unless you specify `-o FILE`.

---

## Installation

**From the project root (editable install):**

```bash
git clone https://github.com/<owner>/alpha-sound.git
cd alpha-sound
pip install -e .
```

**From PyPI (when published):**

```bash
pip install alphasound
```

**Requirements:** Python 3.9+, `numpy`, `sounddevice` (optional for playback; you can still write WAVs without it).

---

## Usage

**Play alpha sound from text** (uses a temporary file in `~/.tmp`, plays, then deletes it):

```bash
alphasound --text "Hello, World"
```

**Save to a specific file** (file is kept; playback from memory):

```bash
alphasound --text "Hello, World" -o myfile.wav
```

**Only write a WAV, do not play:**

```bash
alphasound --text "Hello" -o out.wav --no-play
```

**Play only, no WAV file** (requires `sounddevice`):

```bash
alphasound --text "Hello" --no-wav
```

**Read text from stdin:**

```bash
echo "Hello, World" | alphasound -o hello.wav
```

**Run as a module:**

```bash
python -m alphasound --text "Hello, World" -o hello.wav
```

**Show help:**

```bash
alphasound
# or
alphasound -h
```

| Option      | Short | Description                                                                                     |
| ----------- | ----- | ----------------------------------------------------------------------------------------------- |
| `--text`    | `-t`  | Input text (hashed to derive carrier, duration, volume). If omitted, read from stdin.           |
| `--output`  | `-o`  | Write WAV to this path. If omitted, a temp file in `~/.tmp` is used and deleted after playback. |
| `--no-play` | —     | Do not play; only write the WAV (when `-o` is given).                                           |
| `--no-wav`  | —     | Do not write a WAV; only play (requires sounddevice).                                           |

---

## Programmatic API

```python
from alphasound import Params, synth_alpha_from_text, write_wav, play_audio

# Default parameters (10 Hz beat, 44.1 kHz, 5–20 s, carrier 160–240 Hz)
p = Params()
stereo = synth_alpha_from_text("Hello, World", p)  # shape (n, 2), float32

# Write to disk and/or play
write_wav(stereo, p.sample_rate, "output.wav")
play_audio(stereo, p.sample_rate)  # blocks until finished
```

Check whether playback is available (e.g. before calling `play_audio`):

```python
from alphasound import can_play

if can_play():
    play_audio(stereo, p.sample_rate)
else:
    write_wav(stereo, p.sample_rate, "fallback.wav")
```

---

## Parameters and customization

The `Params` dataclass in `alphasound.params` controls synthesis. Key fields:

| Parameter        | Default | Description                                                             |
| ---------------- | ------- | ----------------------------------------------------------------------- |
| `sample_rate`    | `44100` | Sample rate (Hz).                                                       |
| `beat_hz`        | `10.0`  | Binaural beat frequency (Hz); 10 Hz = alpha band.                       |
| `min_duration_s` | `5.0`   | Minimum duration (s). Hash + text length choose duration in [min, max]. |
| `max_duration_s` | `20.0`  | Maximum duration (s).                                                   |
| `min_carrier_hz` | `160.0` | Minimum carrier frequency (Hz).                                         |
| `max_carrier_hz` | `240.0` | Maximum carrier frequency (Hz).                                         |
| `fade_s`         | `0.5`   | Fade-in and fade-out length (s).                                        |

Text is hashed (SHA-256) to derive carrier, duration, and volume within these bounds; the same text always produces the same stimulus.

---

## Requirements

- **Python:** 3.9+
- **numpy:** ≥ 1.20 (synthesis)
- **sounddevice:** ≥ 0.4 (playback; optional if you only write WAVs)

---

## Disclaimer

The module `alphasound` is provided for **research, education, and experimentation** only. It is **not** a medical device and is **not** intended to diagnose, treat, or prevent any condition. Binaural beats and “brain entrainment” effects are still an active research area; outcomes depend on individual physiology, context, and exposure. If you have epilepsy, seizures, or other neurological or psychiatric conditions, consult a healthcare provider before using rhythmic auditory stimuli. Use at reasonable volume to protect hearing.

However, I, **Zen Master Aditya Patange**, the Creator of alphasound has made this project Open Source to support Shinzen Young's work in the Mindfulness space, and we intend to extend and upgrade the project as a free for all initiative, to help people attain enlightenment, improve their lives, and become healthier and happier, holisitically. In case of partnership requests, email me at `contact.adityapatange@gmail.com` for details.

---

## References

- Berger, H. (1929). Über das Elektrenkephalogramm des Menschen. _Archiv für Psychiatrie und Nervenkrankheiten_, 87(1), 527–570.
- Oster, G. (1973). Auditory beats in the brain. _Scientific American_, 229(4), 94–102.
- For alpha rhythms and EEG: Niedermeyer, E., & da Silva, F. L. (2005). _Electroencephalography: Basic principles, clinical applications, and related fields_. Lippincott Williams & Wilkins.

---

## License

This project is licensed under the permissive MIT License to support fair use globally. See [LICENSE](LICENSE) in this repository.
