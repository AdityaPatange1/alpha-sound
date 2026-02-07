"""Command-line interface for alphasound."""

import argparse
import os
import sys
from typing import Optional

from alphasound.io import can_play, get_temp_wav_path, play_audio, write_wav
from alphasound.params import Params
from alphasound.synth import synth_alpha_from_text


def main(args: Optional[list[str]] = None) -> int:
    """Run the alphasound CLI. Returns exit code."""
    parser = argparse.ArgumentParser(
        prog="alphasound",
        description="Turn text into an alpha (binaural beat @ 10 Hz) audio stimulus and play or save it.",
    )
    parser.add_argument(
        "--text",
        "-t",
        type=str,
        default=None,
        help="Input text (hashed to derive carrier, duration, volume). If omitted, read from stdin.",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        metavar="FILE",
        help="Write WAV to this file (default: temporary file in ~/.tmp, deleted after play).",
    )
    parser.add_argument(
        "--no-play",
        action="store_true",
        help="Do not play audio; only write the WAV file (if --output given).",
    )
    parser.add_argument(
        "--no-wav",
        action="store_true",
        help="Do not write a WAV file; only play (requires sounddevice).",
    )
    raw_args = args if args is not None else sys.argv[1:]
    parsed = parser.parse_args(args)

    text = parsed.text
    if text is None:
        if not raw_args and sys.stdin.isatty():
            parser.print_help()
            return 0
        text = sys.stdin.read().strip()
    if not text:
        print("No text provided. Use --text \"...\" or pipe text on stdin.", file=sys.stderr)
        return 1

    p = Params()
    # When user does not pass -o, always use a temp file in ~/.tmp (never Params.out_wav / alpha.wav)
    out_path: Optional[str]
    if parsed.output is not None:
        out_path = parsed.output
        used_temp = False
    elif parsed.no_wav:
        out_path = None
        used_temp = False
    else:
        out_path = get_temp_wav_path()
        used_temp = True

    stereo = synth_alpha_from_text(text, p)

    if not parsed.no_wav and out_path is not None:
        write_wav(stereo, p.sample_rate, out_path)
        print(f"Wrote: {out_path}")

    if not parsed.no_play:
        try:
            play_audio(stereo, p.sample_rate)
            print("Playback finished.")
        except Exception as e:
            print(f"Playback failed: {e}", file=sys.stderr)
            if parsed.no_wav:
                print("Use -o FILE to save a WAV you can play manually.", file=sys.stderr)
            return 1
        finally:
            if used_temp and out_path is not None and os.path.isfile(out_path):
                try:
                    os.remove(out_path)
                except OSError:
                    pass
    elif not parsed.no_wav:
        print("Skipped playback (--no-play).")
        if used_temp and out_path is not None and os.path.isfile(out_path):
            try:
                os.remove(out_path)
            except OSError:
                pass

    return 0


def entrypoint() -> None:
    """Entry point for console_scripts; exits with code from main()."""
    sys.exit(main())
