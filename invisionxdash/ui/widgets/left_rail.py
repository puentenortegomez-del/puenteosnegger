"""Magnetic Spine left navigation rail."""

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPainter, QColor, QPainterPath, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout

from invisionxdash.ui.theme import SURFACE, EMERALD, DEEP_GREEN, TEXT, MUTED


class BeveledTab(QWidget):
    clicked = Signal(int)

    def __init__(self, index: int, title: str, subtitle: str = "") -> None:
        super().__init__(); self.index = index; self.title = title; self.subtitle = subtitle
        self.active = False; self.setFixedSize(250, 64)

    def mouseReleaseEvent(self, event) -> None:
        self.clicked.emit(self.index)

    def paintEvent(self, event) -> None:
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath(); c = 14
        path.moveTo(0, 0); path.lineTo(self.width(), 0); path.lineTo(self.width(), self.height() - c); path.lineTo(self.width() - c, self.height()); path.lineTo(0, self.height()); path.closeSubpath()
        p.fillPath(path, QColor(DEEP_GREEN) if self.active else QColor(SURFACE).lighter(105)); p.setPen(QColor(EMERALD if self.active else "#29413A")); p.drawPath(path)
        p.setFont(QFont("Rajdhani", 16, QFont.Bold)); p.setPen(QColor(TEXT)); p.drawText(46, 34, self.title)
        if self.subtitle:
            p.setFont(QFont("Inter", 9)); p.setPen(QColor(MUTED)); p.drawText(46, 50, self.subtitle)


class LeftRail(QWidget):
    tab_changed = Signal(int)

    def __init__(self) -> None:
        super().__init__(); self.setFixedWidth(270)
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 35, 20, 20); layout.setSpacing(8)
        self.tabs: list[BeveledTab] = []
        specs = [("INICIO", ""), ("BIBLIOTECA", "0 JUEGOS"), ("PROTON", ""), ("EMULADORES", ""), ("SISTEMA", "")]
        for i, (title, sub) in enumerate(specs):
            tab = BeveledTab(i, title, sub); tab.clicked.connect(self.set_active); layout.addWidget(tab); self.tabs.append(tab)
        layout.addStretch(); self.set_active(0)

    def set_active(self, index: int) -> None:
        for i, tab in enumerate(self.tabs): tab.active = i == index; tab.update()
        self.tab_changed.emit(index)

    def set_game_count(self, count: int) -> None:
        if len(self.tabs) > 1:
            self.tabs[1].subtitle = f"{count} JUEGO{'S' if count != 1 else ''}"
            self.tabs[1].update()
