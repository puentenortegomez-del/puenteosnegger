"""Proton compatibility manager."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox
from PySide6.QtGui import QFont

from invisionxdash.data.models import Game
from invisionxdash.ui.theme import TEXT, MUTED, CYAN, EMERALD


class ProtonRow(QWidget):
    def __init__(self, game: Game) -> None:
        super().__init__()
        self.selected = False
        self.setFixedHeight(72)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 8, 18, 8)
        name = QLabel(game.title)
        name.setFont(QFont("Rajdhani", 14, QFont.Bold))
        name.setStyleSheet(f"color: {TEXT};")
        name.setFixedWidth(260)
        layout.addWidget(name)

        self.compatibility = QComboBox()
        self.compatibility.addItems(["Proton Experimental", "Proton 9.0-4", "GE-Proton9-20", "Nativo Linux"])
        if game.compatible in [self.compatibility.itemText(i) for i in range(self.compatibility.count())]:
            self.compatibility.setCurrentText(game.compatible)
        self.compatibility.setFixedWidth(220)
        layout.addWidget(self.compatibility)

        self.checks: list[QCheckBox] = []
        for text, checked in [("GameMode", True), ("MangoHud", False), ("Shaders", True)]:
            check = QCheckBox(text)
            check.setChecked(checked)
            layout.addWidget(check)
            self.checks.append(check)

        state = QLabel("VERIFICADO" if game.appid[-1] in "02468" else "JUGABLE")
        state.setStyleSheet(f"color: {CYAN if 'JUGABLE' in state.text() else EMERALD};")
        layout.addWidget(state)

    def set_selected(self, selected: bool) -> None:
        self.selected = selected
        border = "#00E676" if selected else "#26323A"
        self.setStyleSheet(f"ProtonRow {{ border: 1px solid {border}; background: #10151C; }}")

    def confirm(self) -> None:
        self.compatibility.showPopup()

    def navigate_left(self) -> None:
        index = max(0, self.compatibility.currentIndex() - 1)
        self.compatibility.setCurrentIndex(index)

    def navigate_right(self) -> None:
        index = min(self.compatibility.count() - 1, self.compatibility.currentIndex() + 1)
        self.compatibility.setCurrentIndex(index)


class ProtonView(QWidget):
    def __init__(self, games: list[Game]) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("GESTOR DE COMPATIBILIDAD LINUX")
        title.setFont(QFont("Rajdhani", 22, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT};")
        layout.addWidget(title)

        self.rows: list[ProtonRow] = []
        self.selected_row = 0
        if not games:
            empty = QLabel("NO HAY JUEGOS PARA CONFIGURAR")
            empty.setStyleSheet(f"color: {MUTED}; font-size: 16px;")
            layout.addWidget(empty)
        for game in games[:14]:
            row = ProtonRow(game)
            layout.addWidget(row)
            self.rows.append(row)
        layout.addStretch()
        self._select_row(0)

    def _select_row(self, index: int) -> None:
        if not self.rows:
            return
        self.selected_row = max(0, min(index, len(self.rows) - 1))
        for i, row in enumerate(self.rows):
            row.set_selected(i == self.selected_row)

    def navigate_up(self) -> None:
        self._select_row(self.selected_row - 1)

    def navigate_down(self) -> None:
        self._select_row(self.selected_row + 1)

    def navigate_left(self) -> None:
        self.rows[self.selected_row].navigate_left()

    def navigate_right(self) -> None:
        self.rows[self.selected_row].navigate_right()

    def confirm(self) -> None:
        if self.rows:
            self.rows[self.selected_row].confirm()
