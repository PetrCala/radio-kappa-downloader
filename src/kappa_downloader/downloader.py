"""Core logic for downloading YouTube playlists as audio."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

try:
    from yt_dlp import YoutubeDL  # type: ignore
except ModuleNotFoundError as exc:  # pragma: no cover - exercised in production only
    raise ImportError(
        "yt-dlp is required to run the downloader. Install it via `pip install yt-dlp`."
    ) from exc


@dataclass(slots=True)
class DownloadResult:
    """Describes a single downloaded file."""

    filepath: Path


class DownloadError(RuntimeError):
    """Raised when the playlist download fails."""


DEFAULT_AUDIO_FORMAT = "mp3"
DEFAULT_AUDIO_QUALITY = "192"


def _sanitize_url(url: str) -> str:
    """Return a stripped URL and validate it's non-empty."""

    cleaned = url.strip()
    if not cleaned:
        raise ValueError("Playlist URL must not be empty.")
    return cleaned


def download_playlist_audio(
    playlist_url: str,
    output_dir: Path | str,
    *,
    audio_format: str = DEFAULT_AUDIO_FORMAT,
    audio_quality: str = DEFAULT_AUDIO_QUALITY,
    quiet: bool = False,
) -> List[DownloadResult]:
    """Download every entry from *playlist_url* to *output_dir* as audio files.

    Parameters
    ----------
    playlist_url:
        URL of the YouTube playlist to download.
    output_dir:
        Directory where the processed audio files will be stored.
    audio_format / audio_quality:
        FFmpeg codec and bitrate passed to yt-dlp's postprocessor.
    quiet:
        When ``True`` the underlying downloader suppresses verbose output.

    Returns
    -------
    list[DownloadResult]
        Collection of finished downloads (one entry per emitted media file).

    Raises
    ------
    ValueError
        If *playlist_url* is blank.
    DownloadError
        If yt-dlp signals a failure.
    """

    cleaned_url = _sanitize_url(playlist_url)
    destination = Path(output_dir).expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)

    completed: list[DownloadResult] = []

    def _progress_hook(status: dict) -> None:
        if status.get("status") != "finished":
            return
        filename = status.get("filename")
        if not filename:
            return
        completed.append(DownloadResult(Path(filename)))

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": str(destination / "%(title)s.%(ext)s"),
        "noplaylist": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_format,
                "preferredquality": audio_quality,
            },
            {"key": "FFmpegMetadata"},
        ],
        "quiet": quiet,
        "no_warnings": quiet,
        "progress_hooks": [_progress_hook],
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([cleaned_url])
    except Exception as err:  # pragma: no cover - relies on yt-dlp internals
        raise DownloadError("Playlist download failed") from err

    return completed


__all__ = [
    "DownloadError",
    "DownloadResult",
    "download_playlist_audio",
]
