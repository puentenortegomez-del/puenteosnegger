"""Top status header."""

from datetime import datetime
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QColor, QFont, QPainterPath
from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout

from invisionxdash.ui.theme import TEXT, MUTED, EMERALD


class XMark(QWidget):
    def __init__(self) -> None:
        super().__init__(); self.setFixedSize(54, 54)

    def paintEvent(self, event) -> None:
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath(); path.moveTo(9, 9); path.lineTo(27, 27); path.lineTo(45, 9); path.lineTo(36, 27); path.lineTo(45, 45); path.lineTo(27, 27); path.lineTo(9, 45); path.lineTo(18, 27); path.closeSubpath()
        p.fillPath(path, QColor(EMERALD)); p.setPen(QColor("#9CFFCB")); p.drawPath(path)


class TopHeader(QWidget):
    def __init__(self) -> None:
        super().__init__(); self.setFixedHeight(72)
        layout = QHBoxLayout(self); layout.setContentsMargins(44, 8, 44, 8)
        mark = XMark(); layout.addWidget(mark)
        brand = QVBoxLayout(); title = QLabel("INVISIONX"); title.setFont(QFont("Rajdhani", 22, QFont.Bold)); title.setStyleSheet(f"color: {TEXT};")
        sub = QLabel("invisionxdash • BUILD 100 (GENESIS)"); sub.setFont(QFont("Inter", 9)); sub.setStyleSheet(f"color: {MUTED};")
        brand.addWidget(title); brand.addWidget(sub); layout.addLayout(brand); layout.addStretch()
        self.profile = QLabel("●  PERFIL LOCAL"); self.profile.setStyleSheet(f"color: {TEXT}; font-size: 13px;"); layout.addWidget(self.profile); layout.addSpacing(16)
        self.clock = QLabel(); self.clock.setStyleSheet(f"color: {TEXT}; font-size: 14px;"); layout.addWidget(self.clock)
        self.battery = None
        timer = QTimer(self); timer.timeout.connect(self.update_clock); timer.start(1000); self.update_clock()

    def set_battery(self, battery: int) -> None:
        self.battery = max(0, min(100, battery))
        self.update_clock()

    def update_clock(self) -> None:
        battery_text = f"  ◉  {self.battery}%" if self.battery is not None else ""
        self.clock.setText(datetime.now().strftime("%H:%M") + battery_text)
