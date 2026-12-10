"""Polygon-based beveled widgets with no rounded QSS."""

from PySide6.QtCore import Property, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QFont, QLinearGradient
from PySide6.QtWidgets import QWidget

from invisionxdash.ui.theme import OBSIDIAN, SURFACE, EMERALD, DEEP_GREEN, TEXT


class BeveledWidget(QWidget):
    def __init__(self, parent: QWidget | None = None, bevel: int = 10, cut_top_left=False, cut_bottom_right=False) -> None:
        super().__init__(parent)
        self._bevel = bevel
        self._border_color = QColor(EMERALD)
        self._cut_tl = cut_top_left
        self._cut_br = cut_bottom_right

    def path(self) -> QPainterPath:
        w, h, c = self.width(), self.height(), self._bevel
        p = QPainterPath(); p.moveTo(c if self._cut_tl else 0, 0)
        p.lineTo(w, 0); p.lineTo(w, h - c if self._cut_br else h)
        p.lineTo(w - c if self._cut_br else w, h); p.lineTo(0, h)
        p.lineTo(0, c if self._cut_tl else 0); p.closeSubpath()
        return p

    def get_border_color(self): return self._border_color
    def set_border_color(self, value): self._border_color = QColor(value); self.update()
    border_color = Property(QColor, get_border_color, set_border_color)


class BeveledButton(BeveledWidget):
    clicked = Signal()

    def __init__(self, text: str = "", parent: QWidget | None = None, primary: bool = False) -> None:
        super().__init__(parent, 10, True, True)
        self._text = text
        self.primary = primary
        self.setCursor(Qt.ArrowCursor)
        self.setMinimumHeight(44)
        self.setFocusPolicy(Qt.StrongFocus)

    def text(self) -> str:
        return self._text

    def setText(self, text: str) -> None:
        self._text = text
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self); painter.setRenderHint(QPainter.Antialiasing)
        path = self.path()
        if self.primary:
            gradient = QLinearGradient(0, 0, self.width(), 0)
            gradient.setColorAt(0, QColor(DEEP_GREEN)); gradient.setColorAt(1, QColor("#00B248"))
            painter.fillPath(path, gradient)
        else:
            painter.fillPath(path, QColor(SURFACE).lighter(105 if self.underMouse() or self.hasFocus() else 100))
        border = EMERALD if self.hasFocus() or self.underMouse() else "#29413A"
        painter.setPen(QColor(border)); painter.drawPath(path)
        painter.setPen(QColor(TEXT)); painter.setFont(QFont("Rajdhani", 13, QFont.Bold))
        painter.drawText(self.rect(), Qt.AlignCenter, self._text)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.isAutoRepeat():
            event.accept()
            return
        if event.key() in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter):
            self.clicked.emit()
            event.accept()
            return
        super().keyPressEvent(event)
