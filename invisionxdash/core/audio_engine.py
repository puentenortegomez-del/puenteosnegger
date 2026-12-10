"""Synthesized UI sounds using pygame mixer and numpy."""

import numpy as np

try:
    import pygame
except Exception:
    pygame = None


class SoundEngine:
    def __init__(self, sample_rate: int = 44100) -> None:
        self.sample_rate = sample_rate
        self.enabled = True
        self._buffers: dict[str, object] = {}
        if pygame is not None:
            try:
                pygame.mixer.init(frequency=sample_rate, size=-16, channels=1)
            except Exception:
                pass
        self._precache()

    def _tone(self, frequencies: list[float], duration: float, envelope: str = "decay") -> object:
        if pygame is None:
            return None
        t = np.linspace(0, duration, int(self.sample_rate * duration), endpoint=False)
        wave = np.zeros_like(t)
        for frequency in frequencies:
            wave += np.sin(2 * np.pi * frequency * t)
        wave /= max(1, len(frequencies))
        if envelope == "decay":
            wave *= np.exp(-6 * t)
        else:
            wave *= np.clip(t * 20, 0, 1) * np.clip((duration - t) * 12, 0, 1)
        samples = np.asarray(wave * 16000, dtype=np.int16)
        return pygame.sndarray.make_sound(samples)

    def _precache(self) -> None:
        if pygame is None:
            return
        self._buffers = {
            "navigate": self._tone([220], 0.08),
            "tab": self._tone([100, 400], 0.12),
            "confirm": self._tone([523, 659], 0.15),
            "back": self._tone([110], 0.20),
            "achievement": self._tone([130, 196, 262], 0.40),
        }

    def play(self, name: str) -> None:
        if not self.enabled:
            return
        sound = self._buffers.get(name)
        if sound is not None:
            try:
                sound.play()
            except Exception:
                pass
