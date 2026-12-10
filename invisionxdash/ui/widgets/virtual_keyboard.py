"""On-screen virtual keyboard for controller search."""

from PySide6.QtWidgets import QWidget, QGridLayout, QPushButton
from PySide6.QtCore import Signal


class VirtualKeyboard(QWidget):
    key_selected = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        layout = QGridLayout(self); layout.setSpacing(6)
        keys = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + ["BACK", "SPACE"]
        for i, key in enumerate(keys):
            button = QPushButton(key)
            button.setMinimumSize(64, 42)
            button.clicked.connect(lambda checked=False, k=key: self.key_selected.emit(k))
            layout.addWidget(button, i // 10, i % 10)
