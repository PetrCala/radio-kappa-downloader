from __future__ import annotations

import importlib
import sys
import types
from pathlib import Path

import pytest


@pytest.fixture()
def downloader_module(monkeypatch):
    dummy_module = types.ModuleType("yt_dlp")

    class DummyYoutubeDL:
        last_opts = None
        downloaded_entries = None

        def __init__(self, opts):
            type(self).last_opts = opts

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def download(self, entries):
            type(self).downloaded_entries = entries
            for hook in self.last_opts.get("progress_hooks", []):
                hook({"status": "finished", "filename": "/tmp/file.mp3"})

    dummy_module.YoutubeDL = DummyYoutubeDL
    monkeypatch.setitem(sys.modules, "yt_dlp", dummy_module)

    if "kappa_downloader.downloader" in sys.modules:
        module = importlib.reload(sys.modules["kappa_downloader.downloader"])
    else:
        module = importlib.import_module("kappa_downloader.downloader")

    return module, DummyYoutubeDL


def test_rejects_blank_url(downloader_module, tmp_path):
    module, _ = downloader_module
    with pytest.raises(ValueError):
        module.download_playlist_audio("   ", tmp_path)


def test_configures_yt_dlp_and_returns_results(downloader_module, tmp_path):
    module, dummy = downloader_module
    target_dir = tmp_path / "media"
    results = module.download_playlist_audio(
        "https://example.com/playlist",
        target_dir,
        audio_format="aac",
        audio_quality="160",
        quiet=True,
    )

    assert target_dir.exists()

    opts = dummy.last_opts
    assert opts["outtmpl"] == str(target_dir / "%(title)s.%(ext)s")
    assert opts["postprocessors"][0]["preferredcodec"] == "aac"
    assert opts["postprocessors"][0]["preferredquality"] == "160"
    assert opts["quiet"] is True
    assert dummy.downloaded_entries == ["https://example.com/playlist"]

    assert len(results) == 1
    assert results[0].filepath == Path("/tmp/file.mp3")


def test_wraps_errors_from_yt_dlp(downloader_module, tmp_path, monkeypatch):
    module, dummy = downloader_module

    def crash(self, entries):  # pragma: no cover - ensures error path tested
        raise RuntimeError("boom")

    monkeypatch.setattr(dummy, "download", crash, raising=False)

    with pytest.raises(module.DownloadError):
        module.download_playlist_audio("https://example.com/playlist", tmp_path)
