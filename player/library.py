"""Finds the cartridges, the SpiffBoy mods and the kit of the SDK under a folder, each by its own ids."""

import re
from dataclasses import dataclass
from pathlib import Path

from .words import say

SKIPPED = {"Backups", "workshop-downloads", "steamcmd", "node_modules", "art", "dumps", "tools", "docs", "tests"}
DEEPEST = 7
BASE = "SpiffBoy"
KIT = "SpiffBoySDK"
DEV = "-DEV"
REGISTERS = "SpiffBoy.Cartridges.register"
ROBOTS = Path("SDK") / "tests" / "robots" / "run_robots.py"


@dataclass(frozen=True)
class Game:
    """Holds what the player knows of a cartridge before it runs: its mod, its id, its folder, its title and its files."""

    mod: str
    id: str
    title: str
    folder: str
    media: Path
    base: Path

    @property
    def dev(self):
        """Returns true for a cartridge of a Development mod."""
        return self.mod.endswith(DEV)

    @property
    def key(self):
        """Returns the name no other cartridge has, made of the id of the mod and the id of the game."""
        return self.mod + "." + self.id

    @property
    def label(self):
        """Returns the picture of the label of the cartridge, or None when it has none."""
        path = self.media / "ui" / self.folder / "label.png"
        return path if path.is_file() else None

    @property
    def languages(self):
        """Returns the codes of the languages the game has texts in."""
        return sorted(path.stem for path in (self.media / "lua" / "shared" / self.folder / "Translate").glob("*.json")) or ["EN"]


class Library:
    """Holds every cartridge found under a folder, and the kit that runs them."""

    def __init__(self, root):
        """Searches the folder for the mods and reads their cartridges."""
        self.root = Path(root)
        mods = {}
        for folder in mods_under(self.root, 0):
            mods.setdefault(folder.resolve(), mod_id(folder))
        self.bases = {name: folder / "common" / "media" for folder, name in mods.items() if name in (BASE, BASE + DEV)}
        kits = {name: folder / ROBOTS for folder, name in mods.items() if name in (KIT, KIT + DEV) and (folder / ROBOTS).is_file()}
        if not self.bases or not kits:
            raise FileNotFoundError(say("missing", folder=self.root))
        self.kit = kits[max(kits, key=len)].parents[2]
        self.games = sorted((game for folder, name in mods.items() for game in self.games_of(folder, name)), key=lambda g: (g.title.lower(), g.mod))

    def base_for(self, mod):
        """Returns the media folder of the SpiffBoy a mod runs on: the Development one for a Development mod, the other one otherwise."""
        wanted = BASE + DEV if mod.endswith(DEV) else BASE
        return self.bases.get(wanted)

    def games_of(self, folder, mod):
        """Returns the cartridges a mod registers, when the SpiffBoy it runs on is there."""
        base = self.base_for(mod)
        for path in sorted(folder.glob("*/media/lua/shared/*/Games/*/Definition.lua")):
            text = path.read_text(encoding="utf-8", errors="replace")
            if base and REGISTERS in text:
                shared = path.parents[3]
                yield Game(mod, field(text, "id"), field(text, "title"), path.parent.relative_to(shared).as_posix(), shared.parents[1], base)


def field(text, name):
    """Returns a text field of a definition."""
    return re.search(r'^\s*%s\s*=\s*"([^"]+)"' % name, text, re.M).group(1)


def mod_id(folder):
    """Returns the id a mod gives itself in its mod.info."""
    return re.search(r"^id=(.+)$", (folder / "mod.info").read_text(encoding="utf-8", errors="replace"), re.M).group(1).strip()


def mods_under(folder, depth):
    """Returns the folders of the mods under a folder, the copies and the work folders left out."""
    try:
        items = list(folder.iterdir())
    except PermissionError:
        return
    if any(item.name == "mod.info" for item in items):
        yield folder
        return
    if depth == DEEPEST:
        return
    for item in items:
        if item.is_dir() and item.name not in SKIPPED and item.name[0] not in "._":
            yield from mods_under(item, depth + 1)
