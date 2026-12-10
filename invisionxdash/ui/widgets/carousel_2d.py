"""Lightweight 2.5D game cover carousel with dynamic remote artwork."""

from PySide6.QtCore import Signal, Qt, QEasingCurve, QPropertyAnimation, Property
from PySide6.QtGui import QPainter, QColor, QImage, QPixmap
from PySide6.QtWidgets import QWidget

from invisionxdash.data.demo_data import cover_image
from invisionxdash.data.models import Game
from invisionxdash.services.cover_resolver import CoverResolver


class Carousel2D(QWidget):
    selection_changed = Signal(object)

    def __init__(self, games: list[Game]) -> None:
        super().__init__()
        self.games = games
        self.index = 0
        self.covers: dict[int, QPixmap] = {}
        self.cover_resolver = CoverResolver()
        self.cover_resolver.cover_ready.connect(self._cover_ready)
        self.setMinimumHeight(390)
        self._slide_offset = 0.0

        for index, game in enumerate(games[:12]):
            if game.cover_url:
                self.cover_resolver.resolve(game.title, game.appid)

    def _cover_ready(self, title: str, path: str) -> None:
        if not path:
            return
        image = QImage(path)
        if image.isNull():
            return
        for index, game in enumerate(self.games):
            if game.title == title:
                pixmap = QPixmap.fromImage(image)
                self.covers[index] = pixmap
        self.update()

    def get_cover(self, index: int) -> QPixmap:
        if not self.games:
            return QPixmap()
        index %= len(self.games)
        if index not in self.covers:
            game = self.games[index]
            if game.cover:
                image = QImage(game.cover)
                if not image.isNull():
                    pixmap = QPixmap.fromImage(image)
                else:
                    pixmap = QPixmap.fromImage(cover_image(game.title, game.accent, index))
            else:
                pixmap = QPixmap.fromImage(cover_image(game.title, game.accent, index))
            self.covers[index] = pixmap
        return self.covers[index]

    def move_selection(self, direction: int) -> None:
        if not self.games:
            return
        self.index = (self.index + direction) % len(self.games)
        anim = QPropertyAnimation(self, b"slide_offset", self)
        anim.setDuration(260)
        anim.setStartValue(direction * 54.0)
        anim.setEndValue(0.0)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        self._anim = anim
        self.selection_changed.emit(self.games[self.index])

        nearby = (self.index - 2) % len(self.games)
        for offset in range(-2, 4):
            game_index = (self.index + offset) % len(self.games)
            game = self.games[game_index]
            if game.cover_url:
                self.cover_resolver.resolve(game.title, game.appid)
        self.update()

    def get_slide_offset(self) -> float:
        return self._slide_offset

    def set_slide_offset(self, value: float) -> None:
        self._slide_offset = value
        self.update()

    slide_offset = Property(float, get_slide_offset, set_slide_offset)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        if not self.games:
            painter.fillRect(self.rect(), QColor("#080B0E"))
            painter.end()
            return
        painter.setRenderHint(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        cover_h = min(int(h * 0.82), 390)
        cover_w = int(cover_h * 2 / 3)
        active_x = max(30, int(w * 0.19)) + int(self._slide_offset)
        base_y = int(h * 0.02)

        for offset in range(5, 0, -1):
            game_index = (self.index - offset) % len(self.games)
            scaled_w = int(cover_w * (0.64 - max(0, offset - 3) * 0.03))
            scaled_h = int(scaled_w * 1.5)
            x = active_x - cover_w - 34 - (offset - 1) * int(cover_w * 0.42)
            pixmap = self.get_cover(game_index).scaled(scaled_w, scaled_h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            painter.setOpacity(0.52)
            painter.drawPixmap(max(-scaled_w + 18, x), base_y + (cover_h - scaled_h) // 2 + 10, pixmap)

        painter.setOpacity(1)
        for offset in range(1, 6):
            game_index = (self.index + offset) % len(self.games)
            scale = max(0.48, 1.0 - offset * 0.14)
            scaled_w = int(cover_w * scale)
            scaled_h = int(scaled_w * 1.5)
            x = active_x + cover_w + 18 + (offset - 1) * int(cover_w * 0.78)
            if x > w:
                continue
            pixmap = self.get_cover(game_index).scaled(scaled_w, scaled_h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            painter.setOpacity(1.0 - offset * 0.13)
            painter.drawPixmap(x, base_y + (cover_h - scaled_h) // 2 + 12, pixmap)

        painter.setOpacity(1)
        active = self.get_cover(self.index).scaled(cover_w, cover_h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QColor("#00E676"))
        painter.drawRect(active_x - 3, base_y - 3, cover_w + 6, cover_h + 6)
        painter.setPen(QColor("#B8FFD5"))
        painter.drawRect(active_x - 1, base_y - 1, cover_w + 2, cover_h + 2)
        painter.drawPixmap(active_x, base_y, active)

        reflection = QPixmap.fromImage(active.toImage().mirrored(False, True))
        painter.setOpacity(0.10)
        painter.drawPixmap(active_x, base_y + cover_h + 8, reflection)

    def navigate_left(self) -> None:
        self.move_selection(-1)

    def navigate_right(self) -> None:
        self.move_selection(1)
