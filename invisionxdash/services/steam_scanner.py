"""Steam library scanner for Linux installations."""

import re
from pathlib import Path
from typing import List

from invisionxdash.data.models import Game


class SteamScanner:
    def scan(self) -> List[Game]:
        roots = [Path.home() / ".local/share/Steam", Path.home() / ".steam/steam"]
        games: list[Game] = []
        for root in roots:
            steamapps = root / "steamapps"
            if not steamapps.exists():
                continue
            for manifest in steamapps.glob("appmanifest_*.acf"):
                text = manifest.read_text(errors="ignore")
                appid_match = re.search(r'"appid"\s*"(\d+)"', text)
                name_match = re.search(r'"name"\s*"([^"]+)"', text)
                if appid_match and name_match:
                    appid = appid_match.group(1)
                    cover = root / "appcache/librarycache" / f"{appid}_library_600x900.jpg"
                    games.append(Game(appid=appid, title=name_match.group(1), cover=str(cover) if cover.exists() else None))
        return games
