"""InvisionX Guide side overlay with performance and power controls."""

from PySide6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve, Signal
from PySide6.QtGui import QPainter, QColor, QPainterPath, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider, QPushButton, QStackedWidget

from invisionxdash.core.power_manager import PowerManager
from invisionxdash.ui.widgets.beveled_widget import BeveledButton
from invisionxdash.ui.theme import OBSIDIAN, EMERALD, TEXT, MUTED, CYAN


class GuideOverlay(QWidget):
    closed = Signal()

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.power = PowerManager(); self.setGeometry(-int(parent.width() * 0.35), 72, int(parent.width() * 0.35), parent.height() - 220)
        self.hide()
        layout = QVBoxLayout(self); layout.setContentsMargins(32, 24, 32, 24)
        title = QLabel("GUÍA INVISIONX"); title.setFont(QFont("Rajdhani", 24, QFont.Bold)); title.setStyleSheet(f"color: {TEXT};"); layout.addWidget(title)
        self.stack = QStackedWidget(); layout.addWidget(self.stack)

        start = QWidget(); start_layout = QVBoxLayout(start)
        for text in ["Volver a Inicio", "Multitarea", "Recientes", "Forzar cierre"]:
            button = BeveledButton(text); button.setFixedHeight(52); start_layout.addWidget(button)
        start_layout.addStretch(); self.stack.addWidget(start)

        performance = QWidget(); perf_layout = QVBoxLayout(performance)
        perf_layout.addWidget(QLabel("HUD: Apagado  •  Solo FPS  •  Compacto  •  Completo"))
        perf_layout.addWidget(QLabel("LIMITADOR FPS"))
        fps_row = QHBoxLayout()
        for value in ["30", "40", "60", "120", "Sin límite"]:
            button = BeveledButton(value); button.setFixedWidth(82); fps_row.addWidget(button)
        perf_layout.addLayout(fps_row)
        perf_layout.addWidget(QLabel("TDP 15W  —————————  45W+"))
        slider = QSlider(Qt.Horizontal); slider.setRange(15, 45); slider.setValue(28); perf_layout.addWidget(slider)
        fsr = BeveledButton("AMD FSR: ACTIVO", primary=True); fsr.setFixedWidth(220); perf_layout.addWidget(fsr)
        perf_layout.addStretch(); self.stack.addWidget(performance)

        capture = QWidget(); capture_layout = QVBoxLayout(capture)
        capture_layout.addWidget(QLabel("LOGROS DE SESIÓN"))
        capture_layout.addWidget(QLabel("32 completados • 12 capturas"))
        screenshot = BeveledButton("📷 CAPTURAR PANTALLA", primary=True); screenshot.clicked.connect(self.capture_screen); capture_layout.addWidget(screenshot)
        gallery = QLabel("[ GALERÍA DE CAPTURAS ]"); gallery.setStyleSheet(f"color: {MUTED};"); capture_layout.addWidget(gallery); capture_layout.addStretch(); self.stack.addWidget(capture)

        power = QWidget(); power_layout = QVBoxLayout(power)
        for text, callback in [("Suspender Consola", self.power.suspend), ("Reiniciar InvisionX", self.power.reboot), ("Apagar Consola", self.power.poweroff)]:
            button = BeveledButton(text); button.clicked.connect(callback); power_layout.addWidget(button)
        desktop = BeveledButton("Salir a Modo Escritorio Linux"); power_layout.addWidget(desktop); power_layout.addStretch(); self.stack.addWidget(power)

        tabs = QHBoxLayout()
        for i, name in enumerate(["INICIO", "RENDIMIENTO", "CAPTURAS", "ENERGÍA"]):
            button = BeveledButton(name); button.setFixedWidth(150); button.clicked.connect(lambda checked=False, n=i: self.change_tab(n)); tabs.addWidget(button)
        layout.addLayout(tabs)
        self.guide_tab_index = 0

    def change_tab(self, index: int) -> None:
        self.guide_tab_index = index % self.stack.count()
        self.stack.setCurrentIndex(self.guide_tab_index)

    def navigate_left(self) -> None:
        self.change_tab(self.guide_tab_index - 1)

    def navigate_right(self) -> None:
        self.change_tab(self.guide_tab_index + 1)

    def navigate_up(self) -> None:
        self.change_tab(self.guide_tab_index)

    def navigate_down(self) -> None:
        self.change_tab(self.guide_tab_index)

    def paintEvent(self, event) -> None:
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(OBSIDIAN).lighter(104)); p.setPen(QColor(EMERALD)); p.drawLine(self.width() - 2, 0, self.width() - 2, self.height())

    def open(self) -> None:
        self.show(); self.raise_()
        anim = QPropertyAnimation(self, b"pos", self); anim.setDuration(300); anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.setStartValue(QPoint(-self.width(), self.y())); anim.setEndValue(QPoint(0, self.y())); anim.start(); self._open_anim = anim

    def close(self) -> None:
        anim = QPropertyAnimation(self, b"pos", self); anim.setDuration(260); anim.setEasingCurve(QEasingCurve.InCubic)
        anim.setStartValue(self.pos()); anim.setEndValue(QPoint(-self.width(), self.y())); anim.finished.connect(lambda: (super(GuideOverlay, self).hide(), self.closed.emit())); anim.start(); self._close_anim = anim

    def capture_screen(self) -> None:
        from PySide6.QtCore import QProcess
        QProcess.startDetached("grim", ["-t", "png", "/tmp/invisionx_capture.png"])
