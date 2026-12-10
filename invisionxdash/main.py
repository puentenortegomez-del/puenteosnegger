"""InvisionX Dash application entry point."""

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QParallelAnimationGroup, QEasingCurve, QPoint
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QPolygonF, QKeyEvent
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget, QLabel, QGraphicsOpacityEffect

from invisionxdash.core.input_manager import InputManager, FocusManager
from invisionxdash.core.audio_engine import SoundEngine
from invisionxdash.core.toast_manager import ToastManager
from invisionxdash.data.demo_data import available_builds
from invisionxdash.services.steam_scanner import SteamScanner
from invisionxdash.services.heroic_service import HeroicService
from invisionxdash.services.sensor_reader import SensorReader
from invisionxdash.services.update_service import UpdateService
from invisionxdash.ui.theme import load_fonts, OBSIDIAN, EMERALD
from invisionxdash.ui.boot_screen import BootScreen
from invisionxdash.ui.widgets.top_header import TopHeader
from invisionxdash.ui.widgets.left_rail import LeftRail
from invisionxdash.ui.widgets.footer_prompts import FooterPrompts
from invisionxdash.ui.widgets.telemetry_strip import TelemetryStrip
from invisionxdash.ui.views.home_view import HomeView
from invisionxdash.ui.views.library_view import LibraryView
from invisionxdash.ui.views.proton_view import ProtonView
from invisionxdash.ui.views.emulator_view import EmulatorView
from invisionxdash.ui.views.system_view import SystemView
from invisionxdash.ui.guide.guide_overlay import GuideOverlay


class AtmosphericBackground(QWidget):
    def paintEvent(self, event) -> None:
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(OBSIDIAN))
        p.setOpacity(0.10)
        grad1 = QLinearGradient(0, 0, self.width(), self.height())
        grad1.setColorAt(0, QColor(0, 230, 118, 0)); grad1.setColorAt(0.5, QColor(0, 230, 118, 180)); grad1.setColorAt(1, QColor(0, 230, 118, 0))
        p.setBrush(grad1); p.setPen(Qt.NoPen)
        p.drawPolygon(QPolygonF([self.rect().topLeft(), self.rect().topRight(), self.rect().bottomRight()]))
        grad2 = QLinearGradient(self.width(), 0, 0, self.height())
        grad2.setColorAt(0, QColor(56, 189, 248, 0)); grad2.setColorAt(0.5, QColor(56, 189, 248, 110)); grad2.setColorAt(1, QColor(56, 189, 248, 0))
        p.setBrush(grad2); p.drawPolygon(QPolygonF([self.rect().topRight(), self.rect().bottomLeft(), self.rect().bottomRight()]))

        p.setOpacity(0.08)
        p.setPen(QColor("#38BDF8"))
        grid = 54
        for x in range(0, self.width(), grid):
            p.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), grid):
            p.drawLine(0, y, self.width(), y)


class InvisionXMainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("InvisionX Dash")
        self.setMinimumSize(1280, 720)
        self.setCursor(Qt.BlankCursor)
        self.setWindowFlags(Qt.FramelessWindowHint)
        load_fonts()

        self.games = SteamScanner().scan()
        heroic = HeroicService().scan()
        if heroic:
            self.games.extend(heroic)

        central = AtmosphericBackground(); central.setAutoFillBackground(True); self.setCentralWidget(central)
        root = QVBoxLayout(central); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        self.header = TopHeader(); root.addWidget(self.header)

        middle = QHBoxLayout(); middle.setContentsMargins(0, 0, 0, 0); middle.setSpacing(0)
        self.rail = LeftRail(); self.rail.set_game_count(len(self.games)); middle.addWidget(self.rail)
        self.stack = QStackedWidget(); middle.addWidget(self.stack, 1)
        self.home = HomeView(self.games)
        self.library = LibraryView(self.games)
        self.proton = ProtonView(self.games)
        self.emulator = EmulatorView()
        self.system = SystemView(available_builds())
        for view in (self.home, self.library, self.proton, self.emulator, self.system): self.stack.addWidget(view)
        root.addLayout(middle, 1)

        self.telemetry = TelemetryStrip(); root.addWidget(self.telemetry)
        self.footer = FooterPrompts(); root.addWidget(self.footer)

        self.guide = GuideOverlay(self)
        self.sound = SoundEngine()
        self.input = InputManager()
        self.focus = FocusManager(); self.focus.current_view = self.home
        self.toasts = ToastManager(self)

        self.rail.tab_changed.connect(self.change_view)
        self.home.launched.connect(self.launch_game)
        self.input.action.connect(self.handle_action)
        self.system.update_requested.connect(self.check_update)

        self.sensor_reader = SensorReader(); self.sensor_reader.telemetry.connect(self.update_telemetry); self.sensor_reader.start()
        self.update_service = UpdateService()

    def change_view(self, index: int) -> None:
        if index == self.stack.currentIndex():
            return
        views = [self.home, self.library, self.proton, self.emulator, self.system]
        self.focus.current_view = views[index]
        previous_index = self.stack.currentIndex()
        old = self.stack.currentWidget()
        old.setGraphicsEffect(None)
        self.stack.setCurrentIndex(index)
        new_view = self.stack.currentWidget()

        effect = QGraphicsOpacityEffect(new_view)
        effect.setOpacity(0.0)
        new_view.setGraphicsEffect(effect)

        fade = QPropertyAnimation(effect, b"opacity", self)
        fade.setDuration(220)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.setEasingCurve(QEasingCurve.OutCubic)

        slide = QPropertyAnimation(new_view, b"pos", self)
        slide.setDuration(250)
        slide.setStartValue(QPoint(32 if index > previous_index else -32, new_view.y()))
        slide.setEndValue(QPoint(0, new_view.y()))
        slide.setEasingCurve(QEasingCurve.OutCubic)

        group = QParallelAnimationGroup(self)
        group.addAnimation(fade)
        group.addAnimation(slide)
        fade.finished.connect(lambda: new_view.setGraphicsEffect(None))
        group.start()
        new_view._view_anim = group
        self.sound.play("tab")

    def handle_action(self, action: str) -> None:
        if action in ("guide", "start"):
            if self.guide.isVisible(): self.guide.close()
            else: self.guide.open()
            return
        if action == "back":
            if self.guide.isVisible():
                self.guide.close()
            else:
                self.change_view(0)
            return
        if self.guide.isVisible():
            if action == "tabs_left":
                self.guide.navigate_left()
                return
            if action == "tabs_right":
                self.guide.navigate_right()
                return
            if action in ("navigate_left", "navigate_right"):
                getattr(self.guide, action.replace("navigate_", "navigate_"))()
                return
        if action == "tabs_left":
            current = self.stack.currentIndex(); self.rail.set_active((current - 1) % 5); self.sound.play("tab")
        elif action == "tabs_right":
            current = self.stack.currentIndex(); self.rail.set_active((current + 1) % 5); self.sound.play("tab")
        elif action in ("navigate_left", "navigate_right", "navigate_up", "navigate_down"):
            direction = action.removeprefix("navigate_"); self.focus.navigate(direction); self.sound.play("navigate")
        elif action == "confirm":
            current = self.stack.currentWidget()
            if current is self.home:
                self.home.launch()
            elif current is self.library:
                if self.library.cards:
                    card = self.library.cards[self.library.card_index]
                    self.library.game_selected.emit(card.game)
                self.sound.play("confirm")
            elif current is self.proton:
                self.proton.confirm()
            elif current is self.emulator:
                self.emulator.select_system(self.emulator.system_index)
            else:
                self.sound.play("confirm")
        elif action == "search":
            if self.stack.currentWidget() is self.library: self.library.open_search()
            else: self.rail.set_active(1)
        direct_views = {
            "open_home": 0, "open_library": 1, "open_proton": 2,
            "open_emulators": 3, "open_system": 4,
        }
        if action in direct_views:
            if self.guide.isVisible():
                self.guide.close()
            self.rail.set_active(direct_views[action])
            return

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if not self.input.handle_key(event):
            super().keyPressEvent(event)

    def keyReleaseEvent(self, event: QKeyEvent) -> None:
        if event.key() in (
            Qt.Key_Left, Qt.Key_A, Qt.Key_Right, Qt.Key_D,
            Qt.Key_Up, Qt.Key_W, Qt.Key_Down, Qt.Key_S,
            Qt.Key_Tab, Qt.Key_BracketLeft, Qt.Key_BracketRight,
            Qt.Key_PageUp, Qt.Key_PageDown, Qt.Key_Q, Qt.Key_E,
        ):
            self.input.stop_repeat()
        super().keyReleaseEvent(event)

    def launch_game(self, game) -> None:
        self.sound.play("confirm")
        self.toasts.show("JUGANDO", f"{game.title} — lanzando en Proton")
        if game.platform == "STEAM":
            from PySide6.QtCore import QProcess
            QProcess.startDetached("steam", ["-applaunch", str(game.appid)])

    def check_update(self) -> None:
        self.system.progress.setRange(0, 0)
        self.update_service.check()
        self.update_service.manifest_ready.connect(self.update_manifest)

    def update_manifest(self, manifest: dict) -> None:
        latest = manifest.get("latest_build", 100)
        if latest > 100:
            self.toasts.show(f"BUILD {latest} DISPONIBLE", manifest.get("codename", "Nueva actualización"))
        else:
            self.toasts.show("INVISIONX OS", manifest.get("error", "Build 100 • Estás al día"))
        self.system.progress.setRange(0, 100); self.system.progress.setValue(100)

    def update_telemetry(self, data: dict) -> None:
        cpu_temp = data.get("cpu_temp")
        gpu_temp = data.get("gpu_temp")
        cpu_usage = data.get("cpu_usage")
        gpu_usage = data.get("gpu_usage")

        temperature = f"{gpu_temp}°C" if gpu_temp is not None else (f"{cpu_temp}°C" if cpu_temp is not None else "SENSOR --")
        self.telemetry.perf_module.title_label.setText(f"FPS -- • {temperature} • FSR")

        parts: list[str] = []
        if gpu_usage is not None:
            parts.append(f"GPU: {gpu_usage}%")
        if cpu_usage is not None:
            parts.append(f"CPU: {cpu_usage}%")
        self.telemetry.perf_module.subtitle_label.setText(" • ".join(parts) if parts else "Gamescope • Datos disponibles del sistema")

        battery = data.get("battery")
        if battery is not None:
            self.header.set_battery(int(battery))

    def closeEvent(self, event) -> None:
        self.input.shutdown()
        super().closeEvent(event)


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("InvisionX Dash")
    app.setApplicationVersion("100")
    window = InvisionXMainWindow()

    boot = BootScreen()
    boot.finished = window.showFullScreen
    boot.start()
    window.input.install(app)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(run())
