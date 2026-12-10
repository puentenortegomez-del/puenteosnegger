"""2.5 second InvisionX boot sequence."""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QColor, QRadialGradient, QPen, QFont
from PySide6.QtWidgets import QWidget


class BootScreen(QWidget):
    finished = None

    def __init__(self) -> None:
        super().__init__(); self.setAutoFillBackground(True)
        self.progress = 0.0
        self.timer = QTimer(self); self.timer.setInterval(16); self.timer.timeout.connect(self.tick)

    def start(self) -> None:
        self.showFullScreen(); self.timer.start()

    def tick(self) -> None:
        self.progress += 0.016 / 2.5
        self.update()
        if self.progress >= 1:
            self.timer.stop(); self.close()
            if callable(self.finished): self.finished()

    def paintEvent(self, event) -> None:
        p = QPainter(self); p.fillRect(self.rect(), QColor("#000000"))
        cx, cy = self.width() // 2, self.height() // 2
        t = min(1, self.progress / 0.32)
        radius = int(8 * t)
        if radius:
            gradient = QRadialGradient(cx, cy, radius * 4)
            gradient.setColorAt(0, QColor("#DFFFF0")); gradient.setColorAt(0.25, QColor("#00E676")); gradient.setColorAt(1, QColor(0, 230, 118, 0))
            p.setBrush(gradient); p.setPen(Qt.NoPen); p.drawEllipse(cx - radius * 4, cy - radius * 4, radius * 8, radius * 8)
        laser = max(0, min(1, (self.progress - 0.32) / 0.24))
        if laser:
            p.setPen(QPen(QColor("#00E676"), 3)); length = 170 * laser
            p.drawLine(cx - int(length), cy - int(length), cx, cy); p.drawLine(cx, cy, cx + int(length), cy - int(length)); p.drawLine(cx - int(length), cy + int(length), cx, cy); p.drawLine(cx, cy, cx + int(length), cy + int(length))
        title_opacity = max(0, min(1, (self.progress - 0.56) / 0.16))
        if title_opacity:
            p.setOpacity(title_opacity); p.setFont(QFont("Rajdhani", 28, QFont.Bold)); p.setPen(QColor("#F8FAFC")); p.drawText(self.rect().adjusted(0, 180, 0, 0), Qt.AlignCenter, "INVISIONX")
