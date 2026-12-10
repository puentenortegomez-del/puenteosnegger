"""Bottom architectural telemetry strip."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QColor, QFont, QPainterPath, QLinearGradient
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel

from invisionxdash.ui.theme import OBSIDIAN, SURFACE, EMERALD, CYAN, TEXT, MUTED


class Module(QWidget):
    def __init__(self, title: str, subtitle: str) -> None:
        super().__init__(); self.title = title; self.subtitle = subtitle
        layout = QVBoxLayout(self); layout.setContentsMargins(18, 10, 12, 8)
        self.title_label = QLabel(title); self.title_label.setFont(QFont("Rajdhani", 12, QFont.Bold)); self.title_label.setStyleSheet(f"color: {TEXT};")
        self.subtitle_label = QLabel(subtitle); self.subtitle_label.setStyleSheet(f"color: {MUTED}; font-size: 9px;")
        layout.addWidget(self.title_label); layout.addWidget(self.subtitle_label)

    def paintEvent(self, event) -> None:
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath(); c = 10
        path.moveTo(c, 0); path.lineTo(self.width(), 0); path.lineTo(self.width(), self.height() - c); path.lineTo(self.width() - c, self.height()); path.lineTo(0, self.height()); path.lineTo(0, c); path.closeSubpath()
        p.fillPath(path, QColor(SURFACE)); p.setPen(QColor("#29413A")); p.drawPath(path)


class TelemetryStrip(QWidget):
    def __init__(self) -> None:
        super().__init__(); self.setFixedHeight(155)
        layout = QHBoxLayout(self); layout.setContentsMargins(44, 8, 44, 8); layout.setSpacing(12)
        self.game_info = QVBoxLayout()
        self.title = QLabel("CYBERPUNK 2077"); self.title.setFont(QFont("Rajdhani", 34, QFont.Bold)); self.title.setStyleSheet(f"color: {TEXT};")
        self.meta = QLabel("STEAM PROTON • 4K 60 FPS"); self.meta.setStyleSheet(f"color: {MUTED};")
        self.game_info.addWidget(self.title); self.game_info.addWidget(self.meta); layout.addLayout(self.game_info, 3)
        modules = QHBoxLayout()
        self.update_module = Module("BUILD 100 • GENESIS", "InvisionX OS • Al día")
        self.perf_module = Module("60 FPS • 52°C • FSR", "GPU: 42% • CPU: 38%")
        self.achievement_module = Module("LOGROS • 32 / 44", "72% COMPLETADO")
        modules.addWidget(self.update_module); modules.addWidget(self.perf_module); modules.addWidget(self.achievement_module)
        layout.addLayout(modules, 2)

    def set_game(self, game) -> None:
        self.title.setText(game.title)
        self.meta.setText(f"{game.platform} {game.compatible} • {game.resolution} {game.fps}")
        won, total = game.achievements
        percent = int(won * 100 / max(total, 1))
        self.achievement_module.title_label.setText(f"LOGROS • {won} / {total}")
        self.achievement_module.subtitle_label.setText(f"{percent}% COMPLETADO")
