"""Home view with 2.5D carousel and game detail HUD."""

from PySide6.QtCore import Signal, QPropertyAnimation, QEasingCurve, QPoint, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel

from invisionxdash.data.models import Game
from invisionxdash.ui.widgets.carousel_2d import Carousel2D
from invisionxdash.ui.widgets.beveled_widget import BeveledButton
from invisionxdash.ui.theme import MUTED


class HomeView(QWidget):
    launched = Signal(object)
    search_requested = Signal()

    def __init__(self, games: list[Game]) -> None:
        super().__init__()
        layout = QVBoxLayout(self); layout.setContentsMargins(12, 0, 12, 0)
        self.carousel = Carousel2D(games)
        layout.addWidget(self.carousel, 1)
        footer = QHBoxLayout()
        self.play = BeveledButton("▶  JUGAR  •  CONTINUAR", primary=True)
        self.play.setFixedWidth(280)
        footer.addWidget(self.play); footer.addStretch()
        self.hours = QLabel()
        self.hours.setStyleSheet(f"color: {MUTED};")
        footer.addWidget(self.hours)
        layout.addLayout(footer)
        self.play.clicked.connect(self.launch) if hasattr(self.play, "clicked") else None
        self.carousel.selection_changed.connect(self.selection_changed)
        if games:
            self.selection_changed(games[0])
        else:
            self.empty_label = QLabel("NO HAY JUEGOS INSTALADOS")
            self.empty_label.setAlignment(Qt.AlignCenter)
            self.empty_label.setStyleSheet(f"color: {MUTED}; font-size: 18px; letter-spacing: 2px;")
            layout.insertWidget(0, self.empty_label)
            self.play.setText("INSTALAR JUEGOS")

    def selection_changed(self, game: Game) -> None:
        won, total = game.achievements
        self.hours.setText(f"Última vez: {game.last_played}  •  {game.hours:.1f} hrs  •  {won} / {total} Logros")
        self.fade_in(self.hours)
        anim = QPropertyAnimation(self.hours, b"pos", self)
        anim.setDuration(180)
        anim.setStartValue(QPoint(self.hours.x() + 18, self.hours.y()))
        anim.setEndValue(QPoint(self.hours.x(), self.hours.y()))
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        self.hours._selection_anim = anim

    def fade_in(self, widget):
        animation = QPropertyAnimation(widget, b"pos")
        animation.setDuration(300)
        animation.setStartValue(QPoint(widget.x(), widget.y() + 10))
        animation.setEndValue(QPoint(widget.x(), widget.y()))
        animation.setEasingCurve(QEasingCurve.OutBounce)
        animation.start()

    def launch(self) -> None:
        if not self.carousel.games:
            return
        self.launched.emit(self.carousel.games[self.carousel.index])

    def navigate_left(self) -> None:
        if self.carousel.games:
            self.carousel.navigate_left()

    def navigate_right(self) -> None:
        if self.carousel.games:
            self.carousel.navigate_right()
