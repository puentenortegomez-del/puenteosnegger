"""Unified library grid with filters and virtual search."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QPixmap, QColor, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QGridLayout, QLabel, QDialog, QLineEdit

from invisionxdash.data.demo_data import cover_image
from invisionxdash.data.models import Game
from invisionxdash.ui.widgets.beveled_widget import BeveledButton
from invisionxdash.ui.widgets.virtual_keyboard import VirtualKeyboard
from invisionxdash.ui.theme import TEXT, MUTED, EMERALD


class LibraryCard(QWidget):
    clicked = Signal(object)

    def __init__(self, game: Game, index: int) -> None:
        super().__init__(); self.game = game; self.selected = False; self.setFixedSize(150, 225)
        self.image = QPixmap.fromImage(cover_image(game.title, game.accent, index)).scaled(150, 225, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)

    def paintEvent(self, event) -> None:
        p = QPainter(self); p.drawPixmap(0, 0, self.image)
        p.setPen(QColor(EMERALD if self.selected else "#29313A")); p.drawRect(0, 0, self.width() - 1, self.height() - 1)
        p.fillRect(0, self.height() - 38, self.width(), 38, QColor("#080B0E"))
        p.setPen(QColor(TEXT)); p.setFont(QFont("Inter", 8, QFont.Bold)); p.drawText(8, self.height() - 20, self.game.title[:18])

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.game)
        super().mouseReleaseEvent(event)


class SearchDialog(QDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent); self.setWindowFlags(Qt.FramelessWindowHint); self.setModal(True); self.setStyleSheet("background: #080B0E; color: #F8FAFC;"); self.setFixedSize(760, 420)
        layout = QVBoxLayout(self)
        self.input = QLineEdit(); self.input.setPlaceholderText("Buscar juegos..."); layout.addWidget(self.input)
        keyboard = VirtualKeyboard(); keyboard.key_selected.connect(self.key); layout.addWidget(keyboard)

    def key(self, value: str) -> None:
        if value == "BACK": self.input.backspace()
        elif value == "SPACE": self.input.insert(" ")
        else: self.input.insert(value)


class LibraryView(QWidget):
    game_selected = Signal(object)

    def __init__(self, games: list[Game]) -> None:
        super().__init__(); self.games = games; self.filter_index = 0; self.card_index = 0
        layout = QVBoxLayout(self); layout.setContentsMargins(24, 12, 24, 12)
        filters = QHBoxLayout()
        names = [f"TODOS ({len(games)})", "INSTALADOS", "STEAM", "HEROIC", "EMULADORES", "FAVORITOS"]
        self.filter_buttons: list[BeveledButton] = []
        for name in names:
            button = BeveledButton(name); button.setFixedSize(150, 38); filters.addWidget(button); self.filter_buttons.append(button)
        filters.addStretch(); layout.addLayout(filters)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QScrollArea.NoFrame)
        container = QWidget(); self.grid = QGridLayout(container); self.grid.setSpacing(16)
        self.cards: list[LibraryCard] = []
        for i, game in enumerate(games):
            card = LibraryCard(game, i); card.clicked.connect(lambda g=game: self.game_selected.emit(g))
            self.cards.append(card); self.grid.addWidget(card, i // 5, i % 5)
        if not games:
            empty = QLabel("NO HAY JUEGOS DETECTADOS")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet(f"color: {MUTED}; font-size: 17px; letter-spacing: 2px;")
            empty.setMinimumHeight(260)
            self.grid.addWidget(empty, 0, 0, 1, 5)
        scroll.setWidget(container); layout.addWidget(scroll)

    def open_search(self) -> None:
        dialog = SearchDialog(self)
        dialog.exec()

    def set_filter(self, index: int) -> None:
        self.filter_index = max(0, min(index, len(self.filter_buttons) - 1))
        for i, button in enumerate(self.filter_buttons): button.setText(button.text().replace("•", "")); button.update()

    def navigate_left(self) -> None:
        if self.card_index > 0: self.card_index -= 1; self._select_card()

    def navigate_right(self) -> None:
        if self.card_index + 1 < len(self.cards): self.card_index += 1; self._select_card()

    def navigate_up(self) -> None:
        self.card_index = max(0, self.card_index - 5); self._select_card()

    def navigate_down(self) -> None:
        self.card_index = min(len(self.cards) - 1, self.card_index + 5); self._select_card()

    def _select_card(self) -> None:
        for i, card in enumerate(self.cards): card.selected = i == self.card_index; card.update()
        if self.cards: self.game_selected.emit(self.cards[self.card_index].game)
