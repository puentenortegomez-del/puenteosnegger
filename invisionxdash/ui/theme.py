"""Central visual tokens and fonts for InvisionX Dash."""

from PySide6.QtGui import QColor, QFont, QFontDatabase
from pathlib import Path

OBSIDIAN = "#080B0E"
SURFACE = "#10151C"
EMERALD = "#00E676"
DEEP_GREEN = "#107C10"
CYAN = "#38BDF8"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"


def load_fonts() -> None:
    """Load packaged fonts when available, otherwise use system fallbacks."""
    font_dir = Path(__file__).resolve().parents[1] / "resources" / "fonts"
    if font_dir.exists():
        for path in font_dir.glob("*.ttf"):
            QFontDatabase.addApplicationFont(str(path))


def inter(size: int, weight: int = 500) -> QFont:
    font = QFont("Inter", size)
    font.setWeight(QFont.Weight(weight))
    font.setHintingPreference(QFont.PreferNoHinting)
    return font


def rajdhani(size: int, weight: int = 700) -> QFont:
    font = QFont("Rajdhani", size)
    font.setWeight(QFont.Weight(weight))
    font.setLetterSpacing(QFont.AbsoluteSpacing, max(1, size // 30))
    font.setHintingPreference(QFont.PreferNoHinting)
    return font
