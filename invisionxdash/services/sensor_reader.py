"""Background telemetry reader for Linux sysfs."""

import glob
from PySide6.QtCore import QObject, Signal, QTimer


class SensorReader(QObject):
    telemetry = Signal(dict)

    def __init__(self) -> None:
        super().__init__()
        self.timer = QTimer(self)
        self.timer.setInterval(750)
        self.timer.timeout.connect(self.read)

    def start(self) -> None:
        self.timer.start()

    def stop(self) -> None:
        self.timer.stop()

    def read(self) -> None:
        temperatures: list[int] = []
        for path in glob.glob("/sys/class/thermal/thermal_zone*/temp"):
            try:
                with open(path, "r", encoding="ascii") as handle:
                    temperatures.append(int(handle.read().strip()) // 1000)
            except (OSError, ValueError):
                pass
        battery = None
        for path in glob.glob("/sys/class/power_supply/*/capacity"):
            try:
                with open(path, "r", encoding="ascii") as handle:
                    battery = int(handle.read().strip())
                break
            except (OSError, ValueError):
                pass
        cpu_temp = temperatures[0] if temperatures else None
        gpu_temp = temperatures[-1] if len(temperatures) > 1 else None
        self.telemetry.emit({"cpu_temp": cpu_temp, "gpu_temp": gpu_temp, "cpu_usage": None, "gpu_usage": None, "battery": battery})
