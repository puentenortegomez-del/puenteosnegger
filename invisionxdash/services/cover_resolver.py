"""Dynamic cover resolver for Steam and SteamGrid-style repositories."""

from __future__ import annotations

import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot


class _CoverSignals(QObject):
    ready = Signal(str, str)


class _CoverWorker(QRunnable):
    def __init__(self, title: str, appid: str, cache_dir: Path, signals: _CoverSignals) -> None:
        super().__init__()
        self.title = title
        self.appid = appid
        self.cache_dir = cache_dir
        self.signals = signals

    @Slot()
    def run(self) -> None:
        cache_key = hashlib.sha256(f"{self.appid}:{self.title}".encode()).hexdigest()
        cache_file = self.cache_dir / f"{cache_key}.jpg"
        if cache_file.exists() and cache_file.stat().st_size > 1000:
            self.signals.ready.emit(self.title, str(cache_file))
            return

        urls: list[str] = []
        if self.appid.isdigit():
            urls.append(f"https://cdn.cloudflare.steamstatic.com/steam/apps/{self.appid}/library_600x900_2x.jpg")
            urls.append(f"https://cdn.cloudflare.steamstatic.com/steam/apps/{self.appid}/library_600x900.jpg")

        query = urllib.parse.urlencode({"term": self.title, "l": "spanish", "cc": "ES"})
        try:
            request = urllib.request.Request(
                f"https://store.steampowered.com/api/storesearch/?{query}",
                headers={"User-Agent": "InvisionX-Dash/100"},
            )
            with urllib.request.urlopen(request, timeout=4) as response:
                payload = json.loads(response.read().decode("utf-8", "ignore"))
            for item in payload.get("items", [])[:3]:
                found_appid = str(item.get("id", ""))
                if found_appid:
                    urls.append(f"https://cdn.cloudflare.steamstatic.com/steam/apps/{found_appid}/library_600x900_2x.jpg")
        except Exception:
            pass

        for url in urls:
            try:
                request = urllib.request.Request(url, headers={"User-Agent": "InvisionX-Dash/100"})
                with urllib.request.urlopen(request, timeout=6) as response:
                    data = response.read()
                if len(data) > 1000:
                    self.cache_dir.mkdir(parents=True, exist_ok=True)
                    cache_file.write_bytes(data)
                    self.signals.ready.emit(self.title, str(cache_file))
                    return
            except Exception:
                continue
        self.signals.ready.emit(self.title, "")


class CoverResolver(QObject):
    """Downloads covers asynchronously and caches them under ~/.cache/invisionxdash."""

    cover_ready = Signal(str, str)

    def __init__(self) -> None:
        super().__init__()
        self.cache_dir = Path.home() / ".cache" / "invisionxdash" / "covers"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.pool = QThreadPool.globalInstance()
        self.signals = _CoverSignals()
        self.signals.ready.connect(self.cover_ready)

    def resolve(self, title: str, appid: str) -> None:
        self.pool.start(_CoverWorker(title, appid, self.cache_dir, self.signals))
