"""Queue-based Xbox style notification toasts."""

from PySide6.QtCore import QTimer, Qt, QPoint, Property, QEasingCurve, QPropertyAnimation
from PySide6.QtGui import QPainter, QColor, QPainterPath
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout

from invisionxdash.ui.theme import OBSIDIAN, EMERALD, TEXT, MUTED


class Toast(QWidget):
    def __init__(self, title: str, subtitle: str, parent: QWidget) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self.setFixedSize(420, 82)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(62, 12, 18, 10)
        t = QLabel(title, self)
        t.setStyleSheet(f"color: {TEXT}; font-weight: 700; font-size: 15px;")
        s = QLabel(subtitle, self)
        s.setStyleSheet(f"color: {MUTED}; font-size: 12px;")
        layout.addWidget(t)
        layout.addWidget(s)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        c = 14
        path.moveTo(c, 0); path.lineTo(self.width(), 0); path.lineTo(self.width(), self.height()); path.lineTo(c, self.height()); path.lineTo(0, self.height() - c); path.lineTo(0, c); path.closeSubpath()
        painter.fillPath(path, QColor(OBSIDIAN).lighter(115))
        painter.setPen(QColor(EMERALD)); painter.drawPath(path)
        painter.setPen(QColor(EMERALD)); painter.setBrush(QColor(EMERALD)); painter.drawEllipse(18, 25, 32, 32)


class ToastManager:
    def __init__(self, parent: QWidget) -> None:
        self.parent = parent
        self.queue: list[tuple[str, str]] = []
        self.current: Toast | None = None
        self.timer = QTimer(parent)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._next)

    def show(self, title: str, subtitle: str) -> None:
        self.queue.append((title, subtitle))
        if self.current is None:
            self._next()

    def _next(self) -> None:
        if self.current:
            self.current.hide()
            self.current.deleteLater()
            self.current = None
        if not self.queue:
            return
        title, subtitle = self.queue.pop(0)
        toast = Toast(title, subtitle, self.parent)
        toast.move(self.parent.width() // 2 - toast.width() // 2, self.parent.height() - 170)
        toast.show()
        anim = QPropertyAnimation(toast, b"pos", toast)
        anim.setDuration(400); anim.setEasingCurve(QEasingCurve.OutBack)
        anim.setStartValue(QPoint(toast.x(), toast.y() + 80)); anim.setEndValue(QPoint(toast.x(), toast.y()))
        anim.start(); toast._anim = anim
        self.current = toast
        self.timer.start(5000)
