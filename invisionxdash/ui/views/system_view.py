"""System settings and OTA update center."""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSlider, QPushButton, QProgressBar
from PySide6.QtGui import QFont, QPainter, QColor

from invisionxdash.data.models import Build
from invisionxdash.ui.theme import TEXT, MUTED, EMERALD, CYAN
from invisionxdash.ui.widgets.beveled_widget import BeveledButton


class SystemView(QWidget):
    update_requested = Signal()

    def __init__(self, builds: list[Build]) -> None:
        super().__init__(); layout = QVBoxLayout(self); layout.setContentsMargins(24, 18, 24, 18)
        title = QLabel("SISTEMA • ACTUALIZACIONES Y PANTALLA"); title.setFont(QFont("Rajdhani", 22, QFont.Bold)); title.setStyleSheet(f"color: {TEXT};"); layout.addWidget(title)
        update_row = QHBoxLayout()
        self.check = BeveledButton("BUSCAR ACTUALIZACIONES", primary=True); self.check.setFixedWidth(260)
        self.progress = QProgressBar(); self.progress.setRange(0, 100); self.progress.setValue(100); self.progress.setFixedWidth(260)
        update_row.addWidget(self.check); update_row.addWidget(self.progress); layout.addLayout(update_row)
        timeline = QLabel("  BUILD 100   ———●———   150   ———○———   200   ———○———   250   ———○———   300")
        timeline.setFont(QFont("Rajdhani", 13, QFont.Bold)); timeline.setStyleSheet(f"color: {EMERALD};") ; layout.addWidget(timeline)
        grid = QHBoxLayout()
        left = QVBoxLayout(); right = QVBoxLayout()
        for label, values in [("Resolución", ["1080p", "1440p", "4K"]), ("Frecuencia", ["60 Hz", "120 Hz"]), ("Escalado", ["FSR Calidad", "FSR Rendimiento", "NIS", "Entero"]), ("Nitidez", ["Baja", "Media", "Alta"] )]:
            row = QHBoxLayout(); row.addWidget(QLabel(label)); combo = QComboBox(); combo.addItems(values); row.addWidget(combo); left.addLayout(row)
        left.addWidget(QLabel("Almacenamiento: Juegos 54 GB • Emuladores 8 GB • Sistema 12 GB"))
        right.addWidget(QLabel("Red: Ethernet conectada")); right.addWidget(QLabel("Bluetooth: Mandos visibles para emparejar")); right.addWidget(QLabel("Audio: HDMI/DP activo"))
        grid.addLayout(left, 1); grid.addLayout(right, 1); layout.addLayout(grid); layout.addStretch()
        self.check.clicked.connect(lambda: self.update_requested.emit()) if hasattr(self.check, "clicked") else None

    def set_update_progress(self, value: int) -> None:
        self.progress.setValue(value)
