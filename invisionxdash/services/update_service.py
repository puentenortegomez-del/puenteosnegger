"""Version manifest and package update service."""

import hashlib
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, Signal, QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply


class UpdateService(QObject):
    manifest_ready = Signal(dict)
    download_progress = Signal(int)
    download_ready = Signal(str)

    def __init__(self, manifest_url: str = "https://raw.githubusercontent.com/invisionx/invisionxdash/main/version.json") -> None:
        super().__init__()
        self.manager = QNetworkAccessManager(self)
        self.manifest_url = manifest_url
        self._reply: QNetworkReply | None = None

    def check(self) -> None:
        request = QNetworkRequest(QUrl(self.manifest_url))
        reply = self.manager.get(request)
        reply.finished.connect(lambda: self._manifest_finished(reply))

    def _manifest_finished(self, reply: QNetworkReply) -> None:
        if reply.error() == QNetworkReply.NoError:
            import json
            try:
                self.manifest_ready.emit(json.loads(bytes(reply.readAll()).decode("utf-8")))
            except Exception:
                self.manifest_ready.emit({"latest_build": 100, "codename": "GENESIS", "error": "Manifest inválido"})
        else:
            self.manifest_ready.emit({"latest_build": 100, "codename": "GENESIS", "error": "Sin conexión"})
        reply.deleteLater()

    def download(self, url: str, destination: str) -> None:
        request = QNetworkRequest(QUrl(url))
        reply = self.manager.get(request)
        self._reply = reply
        reply.downloadProgress.connect(lambda a, b: self.download_progress.emit(int(a * 100 / b) if b else 0))
        reply.finished.connect(lambda: self._download_finished(reply, destination))

    def _download_finished(self, reply: QNetworkReply, destination: str) -> None:
        if reply.error() == QNetworkReply.NoError:
            path = Path(destination)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(bytes(reply.readAll()))
            self.download_ready.emit(str(path))
        reply.deleteLater()

    @staticmethod
    def verify_sha256(path: str, expected: str) -> bool:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest().lower() == expected.lower()
