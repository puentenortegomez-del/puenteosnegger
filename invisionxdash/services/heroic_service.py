"""Heroic Games Launcher integration for Epic and GOG."""

from pathlib import Path
from invisionxdash.data.models import Game


class HeroicService:
    def scan(self) -> list[Game]:
        paths = [Path.home() / "GOG Games", Path.home() / "Games/Heroic"]
        games: list[Game] = []
        for folder in paths:
            if folder.exists():
                for entry in folder.iterdir():
                    if entry.is_dir():
                        games.append(Game(appid=entry.name, title=entry.name, platform="HEROIC", compatible="Wine/GE-Proton"))
        return games
