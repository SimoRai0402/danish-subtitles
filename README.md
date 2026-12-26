# Danish → English Subtitles

A small macOS app that generates English subtitles for Danish videos.

## Why I built this
I'm an international student in Denmark. We were recommended some videos
by a Danish content creator, but without subtitles they were impossible
for me to follow. So I built a tool that does the translation for me:
drag in a video, and a few minutes later you can watch it with English subtitles.

![Screenshot](docs/screenshot.png)

## How it works
1. Extracts the audio track with ffmpeg
2. Transcribes and translates it to English with OpenAI's Whisper (large-v3),
   running on the Apple Silicon GPU via MLX
3. Saves an `.srt` file next to the video, so VLC loads it automatically

## Requirements
- Mac with Apple Silicon (M1 or later)
- [Conda](https://docs.conda.io/) (Miniconda or Anaconda)
- [VLC](https://www.videolan.org/) (optional, for the "Watch in VLC" button)

## Installation
​```bash
git clone https://github.com/SimoRai0402/danish-subtitles.git
cd danish-subtitles
conda env create -f environment.yml
conda activate subtitles-dk-en
​```

## Usage
​```bash
python gui.py
​```
The first run downloads the Whisper model (~3 GB), so it takes a few extra minutes.

## Note
This tool is meant for personal use. Please respect the creators' rights
and don't redistribute their videos or the generated subtitles without permission.

## License
MIT