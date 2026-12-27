#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Subtitle pipeline: Danish video -> English .srt file.

Steps:
1. Extract the audio track with ffmpeg (mono, 16 kHz WAV)
2. Transcribe and translate it to English with Whisper (via MLX)
3. Write the segments to an .srt file next to the video
"""

from pathlib import Path
import subprocess
import tempfile
import os


os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"  # hide Hugging Face download bars
import mlx_whisper

MODEL = "mlx-community/whisper-large-v3-mlx"


def extract_audio(video_path: Path, audio_path: Path) -> None:
    """Extract the audio track from the video: mono, 16 kHz, WAV."""
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video_path),
                        "-vn", "-ac", "1", "-ar", "16000", "-y", str(audio_path)],
                       check=True, capture_output=True, text=True)
    except FileNotFoundError as e:
        raise RuntimeError("ffmpeg was not found. Install it with: "
                           "conda install -c conda-forge ffmpeg") from e
    except subprocess.CalledProcessError as e:
        lines = e.stderr.strip().splitlines()
        details = lines[-1] if lines else "unknown error"
        raise RuntimeError("Could not read the audio from this video: it may be "
                           f"corrupted or have no audio track.\n(ffmpeg: {details})") from e


def transcribe_translate(audio_path: Path, model: str = MODEL) -> list[dict]:
    """Return the segments translated to English, each with start, end and text."""
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    results = mlx_whisper.transcribe(str(audio_path), path_or_hf_repo=model,
                                     language="da", task="translate")
    return results["segments"]


def format_timestamp(seconds: float) -> str:
    """Convert seconds to SRT format, e.g. 75.5 -> '00:01:15,500'."""
    ms = round(seconds * 1000)
    s, ms = divmod(ms, 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def write_srt(segments: list[dict], srt_path: Path) -> None:
    """Write the segments to a file in SRT format."""
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    with open(srt_path, "w", encoding="utf-8") as f:
        for n, seg in enumerate(segments, start=1):
            start = format_timestamp(seg["start"])
            end = format_timestamp(seg["end"])
            f.write(f"{n}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{seg['text'].strip()}\n")
            f.write("\n")


def process_video(video_path: Path, on_status=print) -> Path:
    """Run the whole pipeline and return the path of the .srt file."""
    srt_path = Path(video_path).with_suffix(".srt")
    with tempfile.TemporaryDirectory() as audio_dir:
        audio_path = Path(audio_dir) / "audio.wav"
        on_status("Extracting audio...")
        extract_audio(video_path, audio_path)
        on_status("Translating... (the first run may take a few extra minutes)")
        segments = transcribe_translate(audio_path)

    on_status("Writing subtitles...")
    write_srt(segments, srt_path)
    return srt_path


if __name__ == "__main__":
    # Quick test without the GUI: change this path to one of your own videos
    srt = process_video(Path("Video/Video_Hans.mp4"))
    print(srt)