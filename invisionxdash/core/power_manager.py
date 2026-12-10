"""System power operations through systemd-logind."""

from PySide6.QtCore import QProcess


class PowerManager:
    @staticmethod
    def _call(method: str) -> None:
        QProcess.startDetached("busctl", ["call", "org.freedesktop.login1", "/org/freedesktop/login1", "org.freedesktop.login1.Manager", method, "b", "true"])

    def suspend(self) -> None:
        self._call("Suspend")

    def reboot(self) -> None:
        self._call("Reboot")

    def poweroff(self) -> None:
        self._call("PowerOff")
