"""Command line interface for downloading playlist audio."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .downloader import (
    DEFAULT_AUDIO_FORMAT,
    DEFAULT_AUDIO_QUALITY,
    DownloadError,
    download_playlist_audio,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kappa-playlist-to-audio",
        description="Download every video in a YouTube playlist as audio files.",
    )
    parser.add_argument("playlist_url", help="URL of the YouTube playlist")
    parser.add_argument(
        "--output-dir",
        default=Path.cwd() / "downloads",
        type=Path,
        help="Directory where audio files will be written (default: ./downloads)",
    )
    parser.add_argument(
        "--audio-format",
        default=DEFAULT_AUDIO_FORMAT,
        help=f"Audio codec to encode with (default: {DEFAULT_AUDIO_FORMAT})",
    )
    parser.add_argument(
        "--audio-quality",
        default=DEFAULT_AUDIO_QUALITY,
        help=(
            "Audio quality/bitrate passed to ffmpeg (default: "
            f"{DEFAULT_AUDIO_QUALITY})."
        ),
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Silence yt-dlp output except for warnings",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        results = download_playlist_audio(
            args.playlist_url,
            args.output_dir,
            audio_format=args.audio_format,
            audio_quality=args.audio_quality,
            quiet=args.quiet,
        )
    except ValueError as error:
        parser.error(str(error))
        return 2
    except DownloadError as error:
        parser.error(str(error))
        return 1

    if not args.quiet:
        for result in results:
            print(result.filepath)

    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
