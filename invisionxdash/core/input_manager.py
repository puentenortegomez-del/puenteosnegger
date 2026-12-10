"""Unified keyboard, evdev and pygame gamepad input manager."""

from __future__ import annotations

from PySide6.QtCore import QObject, QThread, QTimer, Signal, Qt, QEvent
from PySide6.QtGui import QKeyEvent

try:
    import pygame
except Exception:
    pygame = None

from time import monotonic


class EvdevReader(QThread):
    action = Signal(str)
    released = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.running = True
        self._pressed_absolute: set[str] = set()

    def run(self) -> None:
        try:
            from evdev import InputDevice, ecodes, list_devices
            devices = [InputDevice(path) for path in list_devices()]
            devices = [device for device in devices if device.capabilities().get(ecodes.EV_KEY)]
            if not devices:
                return
            import selectors
            selector = selectors.DefaultSelector()
            for device in devices:
                selector.register(device, selectors.EVENT_READ)
            while self.running:
                events = selector.select(0.05)
                for key, _ in events:
                    device = key.fileobj
                    for event in device.read():
                        if event.type != ecodes.EV_KEY:
                            continue
                        mapping = {
                            ecodes.BTN_SOUTH: "confirm", ecodes.BTN_EAST: "back",
                            ecodes.BTN_NORTH: "search", ecodes.BTN_WEST: "guide",
                            ecodes.BTN_TL: "tabs_left", ecodes.BTN_TR: "tabs_right",
                            ecodes.BTN_START: "start", ecodes.BTN_MODE: "guide",
                        }
                        action = mapping.get(event.code)
                        if action:
                            if event.value == 1:
                                self.action.emit(action)
                            elif event.value == 0:
                                self.released.emit(action)
                        if event.type == ecodes.EV_ABS:
                            if event.code == ecodes.ABS_HAT0X:
                                possible = {"navigate_left", "navigate_right"}
                            elif event.code == ecodes.ABS_HAT0Y:
                                possible = {"navigate_up", "navigate_down"}
                            else:
                                continue
                            if event.value == 0:
                                for released_action in possible & self._pressed_absolute:
                                    self.released.emit(released_action)
                                    self._pressed_absolute.discard(released_action)
                            else:
                                action = ("navigate_left" if event.value < 0 else "navigate_right") if event.code == ecodes.ABS_HAT0X else ("navigate_up" if event.value < 0 else "navigate_down")
                                self._pressed_absolute.add(action)
                                self.action.emit(action)
                            continue
        except Exception:
            return

    def stop(self) -> None:
        self.running = False


class InputManager(QObject):
    action = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._repeat_timer = QTimer(self)
        self._repeat_timer.setInterval(170)
        self._repeat_timer.timeout.connect(self._repeat)
        self._last_action: str | None = None
        self._last_emitted: dict[str, float] = {}

        self.joystick = None
        if pygame is not None:
            try:
                pygame.joystick.init()
                if pygame.joystick.get_count() > 0:
                    self.joystick = pygame.joystick.Joystick(0)
                    self.joystick.init()
            except Exception:
                self.joystick = None

        self._last_axis_action: dict[int, str] = {}
        self.gamepad_timer = QTimer(self)
        self.gamepad_timer.setInterval(40)
        self.gamepad_timer.timeout.connect(self.poll_gamepad)
        if self.joystick is not None:
            self.gamepad_timer.start()

        self.evdev = EvdevReader()
        self.evdev.action.connect(self.emit_action)
        self.evdev.released.connect(self.stop_repeat)
        if self.joystick is None:
            self.evdev.start()

    def handle_key(self, event: QKeyEvent) -> bool:
        if event.isAutoRepeat():
            return True

        mapping = {
            Qt.Key_Return: "confirm", Qt.Key_Enter: "confirm", Qt.Key_Space: "confirm",
            Qt.Key_Escape: "back", Qt.Key_Backspace: "back",
            Qt.Key_Left: "navigate_left", Qt.Key_A: "navigate_left",
            Qt.Key_Right: "navigate_right", Qt.Key_D: "navigate_right",
            Qt.Key_Up: "navigate_up", Qt.Key_W: "navigate_up",
            Qt.Key_Down: "navigate_down", Qt.Key_S: "navigate_down",
            Qt.Key_Slash: "search", Qt.Key_F: "search", Qt.Key_Y: "search",
            Qt.Key_H: "guide", Qt.Key_X: "guide", Qt.Key_G: "guide", Qt.Key_Menu: "guide",
            Qt.Key_Q: "tabs_left", Qt.Key_E: "tabs_right",
            Qt.Key_Tab: "tabs_right", Qt.Key_BracketRight: "tabs_right",
            Qt.Key_BracketLeft: "tabs_left", Qt.Key_PageUp: "tabs_left",
            Qt.Key_PageDown: "tabs_right",
            Qt.Key_F1: "open_home", Qt.Key_F2: "open_library",
            Qt.Key_F3: "open_proton", Qt.Key_F4: "open_emulators", Qt.Key_F5: "open_system",
            Qt.Key_1: "open_home", Qt.Key_2: "open_library", Qt.Key_3: "open_proton",
            Qt.Key_4: "open_emulators", Qt.Key_5: "open_system",
        }
        action = mapping.get(event.key())
        if event.key() == Qt.Key_Tab and event.modifiers() & Qt.ShiftModifier:
            action = "tabs_left"
        if action:
            self.emit_action(action)
            return True
        return False

    def poll_gamepad(self) -> None:
        if pygame is None or self.joystick is None:
            return
        try:
            pygame.event.pump()
            button_actions = {
                0: "confirm", 1: "back", 2: "guide", 3: "search",
                4: "tabs_left", 5: "tabs_right", 6: "back", 7: "start",
                8: "guide", 9: "start", 10: "start",
            }
            for button, action in button_actions.items():
                if button < self.joystick.get_numbuttons() and self.joystick.get_button(button):
                    if not getattr(self, f"_button_{button}", False):
                        setattr(self, f"_button_{button}", True)
                        self.emit_action(action)
                else:
                    setattr(self, f"_button_{button}", False)

            hat_actions = set()
            if self.joystick.get_numhats() > 0:
                hat_x, hat_y = self.joystick.get_hat(0)
                if hat_x < 0: hat_actions.add("navigate_left")
                elif hat_x > 0: hat_actions.add("navigate_right")
                if hat_y < 0: hat_actions.add("navigate_down")
                elif hat_y > 0: hat_actions.add("navigate_up")

            axis_actions: list[str] = []
            if self.joystick.get_numaxes() >= 2:
                left_x = self.joystick.get_axis(0)
                left_y = self.joystick.get_axis(1)
                if left_x < -0.55: axis_actions.append("navigate_left")
                elif left_x > 0.55: axis_actions.append("navigate_right")
                if left_y < -0.55: axis_actions.append("navigate_up")
                elif left_y > 0.55: axis_actions.append("navigate_down")

            actions = hat_actions | set(axis_actions)
            axis_signature = ",".join(sorted(actions))
            if axis_signature and getattr(self, "_axis_signature", "") != axis_signature:
                for action in actions:
                    self.emit_action(action)
            elif not axis_signature:
                self.stop_repeat()
            self._axis_signature = axis_signature
        except Exception:
            return

    def emit_action(self, action: str) -> None:
        repeatable = action.startswith("navigate_") or action.startswith("tabs_")
        current_time = monotonic()
        last_emitted = self._last_emitted.get(action, 0)
        cooldown = 0.10 if repeatable else 0.18
        if current_time - last_emitted < cooldown:
            return
        self._last_emitted[action] = current_time
        self.action.emit(action)
        if repeatable:
            self._last_action = action
            self._repeat_timer.start()
        else:
            self._last_action = None
            self._repeat_timer.stop()

    def _repeat(self) -> None:
        if self._last_action:
            self.action.emit(self._last_action)

    def stop_repeat(self, action: str | None = None) -> None:
        if action is None or self._last_action == action:
            self._last_action = None
            self._repeat_timer.stop()

    def shutdown(self) -> None:
        self.stop_repeat()
        self.gamepad_timer.stop()
        self.evdev.stop()
        if self.evdev.isRunning():
            self.evdev.wait(500)

    def install(self, application: QObject) -> None:
        application.installEventFilter(self)

    def eventFilter(self, watched: QObject, event: object) -> bool:
        if event.type() == QEvent.KeyPress:
            if isinstance(event, QKeyEvent):
                if event.isAutoRepeat():
                    return True
                if self.handle_key(event):
                    return True
        elif event.type() == QEvent.KeyRelease:
            if isinstance(event, QKeyEvent):
                action = self.action_for_key(event)
                if action:
                    self.stop_repeat(action)
        return super().eventFilter(watched, event)

    def action_for_key(self, event: QKeyEvent) -> str | None:
        mapping = {
            Qt.Key_Left: "navigate_left", Qt.Key_A: "navigate_left",
            Qt.Key_Right: "navigate_right", Qt.Key_D: "navigate_right",
            Qt.Key_Up: "navigate_up", Qt.Key_W: "navigate_up",
            Qt.Key_Down: "navigate_down", Qt.Key_S: "navigate_down",
            Qt.Key_Tab: "tabs_right", Qt.Key_Q: "tabs_left", Qt.Key_E: "tabs_right",
            Qt.Key_BracketLeft: "tabs_left", Qt.Key_BracketRight: "tabs_right",
            Qt.Key_PageUp: "tabs_left", Qt.Key_PageDown: "tabs_right",
        }
        action = mapping.get(event.key())
        if event.key() == Qt.Key_Tab and event.modifiers() & Qt.ShiftModifier:
            action = "tabs_left"
        return action


class FocusManager:
    """Central directional focus helper."""

    def __init__(self) -> None:
        self.current_view: object | None = None

    def navigate(self, direction: str) -> None:
        if self.current_view is None:
            return
        method = getattr(self.current_view, f"navigate_{direction}", None)
        if callable(method):
            method()
