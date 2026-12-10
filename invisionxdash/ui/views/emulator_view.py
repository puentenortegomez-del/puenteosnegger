"""Retro console carousel and ROM browser."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget
from PySide6.QtGui import QFont

from invisionxdash.services.emulator_service import EmulatorService
from invisionxdash.ui.widgets.beveled_widget import BeveledButton
from invisionxdash.ui.theme import TEXT, MUTED, CYAN


class EmulatorView(QWidget):
    def __init__(self) -> None:
        super().__init__(); self.service = EmulatorService(); self.system_index = 0
        layout = QVBoxLayout(self); layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("EMULADORES • RETROARCH"); title.setFont(QFont("Rajdhani", 22, QFont.Bold)); title.setStyleSheet(f"color: {TEXT};"); layout.addWidget(title)
        console_row = QHBoxLayout(); self.console_buttons: list[BeveledButton] = []
        for name in EmulatorService.SYSTEMS:
            button = BeveledButton(name); button.setFixedWidth(140); console_row.addWidget(button); self.console_buttons.append(button)
        layout.addLayout(console_row)
        self.rom_list = QListWidget(); layout.addWidget(self.rom_list)
        self.status = QLabel("RetroAchievements • Sin ROMs locales detectadas") ; self.status.setStyleSheet(f"color: {CYAN};"); layout.addWidget(self.status)
        for i, button in enumerate(self.console_buttons): button.clicked.connect(lambda checked=False, n=i: self.select_system(n)) if hasattr(button, "clicked") else None

    def select_system(self, index: int) -> None:
        self.system_index = index
        name = list(EmulatorService.SYSTEMS)[index]
        self.rom_list.clear()
        roms = self.service.list_roms(name)
        if roms:
            self.rom_list.addItems([title for title, path in roms])
            self.status.setText("RetroAchievements • ROMs sincronizadas")
        else:
            self.status.setText(f"{name} • Ninguna ROM instalada")

    def navigate_left(self) -> None:
        self.select_system((self.system_index - 1) % len(self.console_buttons))

    def navigate_right(self) -> None:
        self.select_system((self.system_index + 1) % len(self.console_buttons))
