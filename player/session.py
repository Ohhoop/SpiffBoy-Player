"""Runs one or two consoles with a cartridge in Lua, on the code of SpiffBoy."""

import json
import sys
import time
from pathlib import Path

from lupa.lua51 import LuaRuntime

from .words import say

HERE = Path(__file__).resolve().parent
SAVES = HERE.parent / "saves"


def to_lua(lua, value):
    """Returns a value read from a JSON file as a Lua value, the lists back with their numbers."""
    if isinstance(value, dict):
        return lua.table_from({key: to_lua(lua, inner) for key, inner in value.items()})
    if isinstance(value, list):
        return lua.table_from([to_lua(lua, inner) for inner in value])
    return value


def to_python(value):
    """Returns a Lua value of a save as a value a JSON file can hold, a table numbered from 1 as a list."""
    if not hasattr(value, "items"):
        return value
    pairs = {key: to_python(inner) for key, inner in value.items()}
    if pairs and set(pairs) == set(range(1, len(pairs) + 1)):
        return [pairs[i] for i in range(1, len(pairs) + 1)]
    if any(not isinstance(key, str) for key in pairs):
        raise TypeError(say("mixed_save", keys=", ".join(map(str, pairs))))
    return pairs


class Session:
    """Holds the consoles of a run: one alone with its save, or two joined by a cable with new cartridges."""

    def __init__(self, library, game, language, cabled):
        """Loads the console and the cartridge from their files and switches the consoles on."""
        robots = str(library.kit / "tests" / "robots")
        if robots not in sys.path:
            sys.dont_write_bytecode = True
            sys.path.insert(0, robots)
        import run_robots
        self.calls = run_robots.lua_calls
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        load = run_robots.load_preamble(self.lua, game.base, game.media, language)
        self.player = load(str(HERE / "console.lua"))
        self.game = game
        self.cabled = cabled
        self.file = SAVES / (game.key + ".json")
        self.cable = load(str(HERE / "link.lua"))() if cabled else None
        ports = [self.cable.ports[1], self.cable.ports[2]] if cabled else [None]
        seed = int(time.time())
        self.consoles = [self.player.start(game.folder, game.id, seed + i, self.read_save(), port) for i, port in enumerate(ports)]

    def read_save(self):
        """Returns the save of the cartridge kept on the disk, empty for a new cartridge or on the cable."""
        if self.cabled or not self.file.is_file():
            return self.lua.table_from({})
        return to_lua(self.lua, json.loads(self.file.read_text(encoding="utf-8")))

    def keep_save(self):
        """Writes the save of the cartridge on the disk when the game made a new one."""
        console = self.consoles[0]
        if self.cabled or console.save is None:
            return
        SAVES.mkdir(exist_ok=True)
        self.file.write_text(json.dumps(to_python(console.save), indent=4), encoding="utf-8")
        console.save = None

    def tick(self, buttons):
        """Plays one tick of every console with the buttons held and pressed on each."""
        if self.cable:
            self.cable.advance()
        for console, (held, pressed) in zip(self.consoles, buttons):
            self.player.tick(console, self.lua.table_from(sorted(held)), self.lua.table_from(sorted(pressed)))
        self.keep_save()

    def frame(self, index):
        """Draws a console and returns the draw calls of the frame."""
        self.player.draw(self.consoles[index])
        return self.calls(self.consoles[index].frame)

    def voices(self, index):
        """Returns what each voice of the sound chip of a console puts out."""
        rows = self.player.voices(self.consoles[index])
        return [tuple(rows[i][k] for k in range(1, 5)) for i in range(1, len(rows) + 1)]

    def crash(self):
        """Returns the error that stopped a console, or None."""
        return next((text for text in map(self.player.crash, self.consoles) if text), None)
