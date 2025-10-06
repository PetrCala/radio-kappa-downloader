# Kappa Downloader

Download every video in a YouTube playlist as standalone audio files.

## Requirements

- Python 3.9+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- FFmpeg (required by yt-dlp to extract audio)

## Installation

```bash
pip install .[dev]
```

## Usage

```bash
kappa-playlist-to-audio "https://www.youtube.com/playlist?list=YOUR_PLAYLIST" --output-dir ./downloads
```

Use `--audio-format` and `--audio-quality` to customise the resulting audio files. Add `--quiet`
for minimal console output.

Run with Python directly:

```bash
python -m kappa_downloader "https://www.youtube.com/playlist?list=YOUR_PLAYLIST"
```

## Development

Run the test suite with:

```bash
pytest
```

Lint using Ruff:

```bash
ruff check .
```
