"""Opens the shelf of the SpiffBoy cartridges found in the folder that holds this one, or in the folder given: python play.py [folder]."""

import sys
from pathlib import Path

from player.window import Window

if __name__ == "__main__":
    Window(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]).run()
