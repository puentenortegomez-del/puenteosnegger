"""Data models used throughout the application."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


@dataclass
class Game:
    appid: str
    title: str
    cover: Optional[str] = None
    cover_url: Optional[str] = None
    platform: str = "STEAM"
    compatible: str = "Proton Experimental"
    last_played: str = "Nunca"
    hours: float = 0.0
    achievements: tuple[int, int] = (0, 0)
    fps: str = "60 FPS"
    resolution: str = "4K"
    installed: bool = True
    favorite: bool = False
    accent: str = "#00E676"


@dataclass
class Build:
    number: int
    codename: str
    date: str
    changelog: List[str] = field(default_factory=list)


class ControllerAction(str, Enum):
    CONFIRM = "confirm"
    BACK = "back"
    LEFT = "navigate_left"
    RIGHT = "navigate_right"
    UP = "navigate_up"
    DOWN = "navigate_down"
    TABS_LEFT = "tabs_left"
    TABS_RIGHT = "tabs_right"
    SEARCH = "search"
    GUIDE = "guide"
    START = "start"
