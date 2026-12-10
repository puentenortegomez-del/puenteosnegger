"""Offline demo catalog and telemtry values."""

import random
from typing import List

from PySide6.QtGui import QImage, QColor, QLinearGradient, QPainter, QPainterPath, QFont

from .models import Game, Build


TITLES = [
    "CYBERPUNK 2077", "HALO INFINITE", "FORZA HORIZON 5", "ELDEN RING",
    "HADES", "DARK SOULS III", "WITCHER 3", "RED DEAD II",
    "STARFIELD", "CONTROL", "GEARS 5", "DOOM ETERNAL", "HOLLOW KNIGHT",
    "SEKIRO", "DEATH STRANDING", "HITMAN 3", "BATTLEFIELD 2042", "ORI",
]

COLORS = ["#F1D600", "#48A5C4", "#F27A22", "#C8A13E", "#A92331", "#727272",
          "#D4A01D", "#742B21", "#B6A38A", "#E11D48", "#D45A1B", "#E64A19",
          "#5B79D6", "#8C2626", "#AAB2B3", "#2F3640", "#B95A31", "#1A91A3"]

APPIDS = [1091500, 1240440, 1551360, 1245620, 1145360, 374320, 292030, 1174180,
          1716740, 870780, 1097840, 782330, 367520, 814380, 1850570, 1659040, 1517290, 1057090]


def cover_image(title: str, accent: str, index: int) -> QImage:
    """Generate a stylized 600x900 cover without external assets."""
    image = QImage(600, 900, QImage.Format_RGB32)
    image.fill(QColor("#11151B"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    grad = QLinearGradient(0, 0, 600, 900)
    grad.setColorAt(0, QColor(accent).lighter(115))
    grad.setColorAt(0.52, QColor("#10151C"))
    grad.setColorAt(1, QColor(accent).darker(220))
    painter.fillRect(image.rect(), grad)

    painter.setOpacity(0.28)
    painter.setPen(QColor("#F8FAFC"))
    for y in range(80, 900, 70):
        painter.drawLine(0, y, 600, y - 180)
    painter.setOpacity(1)

    painter.setPen(QColor("#F8FAFC"))
    painter.setFont(QFont("Rajdhani", 44, QFont.Bold))
    words = title.split()
    for row, word in enumerate(words[:3]):
        painter.drawText(45, 690 + row * 55, 510, 50, 0x84, word)

    painter.setPen(QColor(accent))
    painter.setBrush(QColor(accent))
    path = QPainterPath()
    cx = 300 + (index % 3 - 1) * 55
    path.moveTo(cx, 520)
    path.lineTo(cx - 120, 245)
    path.lineTo(cx - 20, 390)
    path.lineTo(cx + 35, 300)
    path.lineTo(cx + 120, 520)
    painter.drawPath(path)
    painter.end()
    return image


def demo_games(count: int = 54) -> List[Game]:
    games: List[Game] = []
    for i in range(count):
        base = i % len(TITLES)
        games.append(Game(
            appid=str(APPIDS[i % len(APPIDS)]), title=TITLES[base] if i < len(TITLES) else f"INVISION TITLE {i:02d}",
            platform=("STEAM" if i % 4 else "NATIVE"), compatible=("Proton Experimental" if i % 3 else "Nativo Linux"),
            last_played=("Ayer" if i == 0 else f"Hace {i % 18 + 1} días"), hours=48.5 + i * 3.7,
            achievements=(32 if i == 0 else 11 + i % 30, 44 if i == 0 else 25 + i % 20),
            favorite=(i in (0, 3, 7, 12)), accent=COLORS[base],
            cover_url=f"https://cdn.cloudflare.steamstatic.com/steam/apps/{APPIDS[i % len(APPIDS)]}/library_600x900_2x.jpg",
        ))
    return games


def available_builds() -> list[Build]:
    return [
        Build(100, "GENESIS", "2026-12-10", ["Inicio directo a Gamescope", "Telemetría en vivo"]),
        Build(150, "NEXUS", "2026-12-09", ["Biblioteca unificada", "Arte Steam 2:3"]),
        Build(200, "PULSE", "2027-03-20", ["Guía dentro del juego", "Quick Resume"]),
        Build(250, "AURA", "2027-07-14", ["Perfiles", "RetroAchievements"]),
        Build(300, "HORIZON", "2027-12-01", ["FSR compositor", "Actualización A/B"]),
    ]


def simulated_sensors() -> dict:
    return {
        "cpu_temp": random.randint(48, 64), "gpu_temp": random.randint(50, 66),
        "cpu_usage": random.randint(22, 48), "gpu_usage": random.randint(35, 78),
        "battery": 88,
    }
