"""RetroArch and ROM discovery service."""

from pathlib import Path


class EmulatorService:
    SYSTEMS = {"PS2": "ps2", "GameCube/Wii": "dolphin", "PSP": "ppsspp", "N64": "mupen64plus", "SNES": "snes9x", "Mega Drive": "genesis_plus_gx", "Arcade": "mame"}

    def list_roms(self, system: str) -> list[tuple[str, str]]:
        rom_dir = Path.home() / "ROMs" / system
        if not rom_dir.exists():
            return []
        return [(entry.stem, str(entry)) for entry in rom_dir.iterdir() if entry.is_file()]
