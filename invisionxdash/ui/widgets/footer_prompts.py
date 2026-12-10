"""Bottom Xbox controller legend."""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

from invisionxdash.ui.theme import MUTED, TEXT


class FooterPrompts(QWidget):
    def __init__(self) -> None:
        super().__init__(); self.setFixedHeight(48)
        layout = QHBoxLayout(self); layout.setContentsMargins(44, 0, 44, 8)
        prompts = [("A / ENTER", "JUGAR"), ("B / ESC", "ATRÁS"), ("Y / F / /", "BUSCAR"), ("X / G / H", "GUÍA"), ("Q/E · LB/RB", "PESTAÑAS")]
        for button, label in prompts:
            item = QLabel(f"  {button}  {label}"); item.setStyleSheet(f"color: {MUTED}; font-size: 11px;"); layout.addWidget(item)
        layout.addStretch()
        version = QLabel("invisionxdash OS v100 • Linux Atomic Kernel • Gamescope 3.14")
        version.setStyleSheet(f"color: {MUTED}; font-size: 10px;"); layout.addWidget(version)
