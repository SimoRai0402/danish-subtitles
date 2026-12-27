# Danish → English Subtitles

A small macOS app that generates English subtitles for Danish videos.

## Why I built this
I'm an international student in Denmark. I was recommended some videos
by a Danish content creator, but without subtitles they were impossible
for me to follow. So I built a tool that does the translation for me:
drag in a video, and a few moments later you can watch it with English subtitles.

![Screenshot](docs/screenshot.png)

## How it works
1. Extracts the audio track with ffmpeg
2. Transcribes and translates it to English with OpenAI's Whisper (large-v3),
   running on the Apple Silicon GPU via MLX
3. Saves an `.srt` file next to the video, so VLC loads it automatically

## Results and limitations
Tested on a MacBook Pro with M1 chip, using the large-v3 model.

- **Speed:** a 4-minute video is processed in about 15–30 seconds
  (with the model already downloaded; the first run also downloads it, ~3 GB).
- **Quality:** clear speech is translated well enough to follow the content.
- **Known limitations:**
  - dialect words are often misrecognized or mistranslated
  - proper names are often misspelled, sometimes differently within the same video
  - over music or silence, Whisper sometimes repeats the previous line
  - subtitle timings are rounded to whole seconds, so sync is good but not frame-accurate

## Requirements
- Mac with Apple Silicon (M1 or later)
- [Conda](https://docs.conda.io/) (Miniconda or Anaconda)
- [VLC](https://www.videolan.org/) (optional, for the "Watch in VLC" button)

## Installation
```bash
git clone https://github.com/SimoRai0402/danish-subtitles.git
cd danish-subtitles
conda env create -f environment.yml
conda activate subtitles-dk-en
```

## Usage
```bash
python gui.py
```
Drag a video into the window. When processing is done, use "Watch in VLC"
or "Show in Finder".

## Note
This tool is meant for personal use. Please respect the creators' rights
and don't redistribute their videos or the generated subtitles without permission.

## License
MIT