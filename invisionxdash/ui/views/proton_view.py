"""Proton compatibility manager."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox
from PySide6.QtGui import QFont

from invisionxdash.data.models import Game
from invisionxdash.ui.theme import TEXT, MUTED, CYAN, EMERALD


class ProtonRow(QWidget):
    def __init__(self, game: Game) -> None:
        super().__init__(); self.setFixedHeight(72)
        layout = QHBoxLayout(self); layout.setContentsMargins(18, 8, 18, 8)
        name = QLabel(game.title); name.setFont(QFont("Rajdhani", 14, QFont.Bold)); name.setStyleSheet(f"color: {TEXT};"); name.setFixedWidth(260)
        layout.addWidget(name)
        compatibility = QComboBox(); compatibility.addItems(["Proton Experimental", "Proton 9.0-4", "GE-Proton9-20", "Nativo Linux"])
        compatibility.setCurrentText(game.compatible if game.compatible in [compatibility.itemText(i) for i in range(compatibility.count())] else compatibility.itemText(0))
        compatibility.setFixedWidth(220); layout.addWidget(compatibility)
        for text, checked in [("GameMode", True), ("MangoHud", False), ("Shaders", True)]:
            check = QCheckBox(text); check.setChecked(checked); layout.addWidget(check)
        state = QLabel("VERIFICADO" if game.appid[-1] in "02468" else "JUGABLE"); state.setStyleSheet(f"color: {CYAN if 'JUGABLE' in state.text() else EMERALD};")
        layout.addWidget(state)


class ProtonView(QWidget):
    def __init__(self, games: list[Game]) -> None:
        super().__init__(); layout = QVBoxLayout(self); layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("GESTOR DE COMPATIBILIDAD LINUX"); title.setFont(QFont("Rajdhani", 22, QFont.Bold)); title.setStyleSheet(f"color: {TEXT};"); layout.addWidget(title)
        for game in games[:14]: layout.addWidget(ProtonRow(game))
        layout.addStretch()
