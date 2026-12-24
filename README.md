# SpiffBoy Player

Plays the cartridges of [SpiffBoy](https://github.com/Ohhoop/SpiffBoy), the handheld console mod for Project Zomboid, in a window of your computer. Project Zomboid does not have to run.

![The shelf of cartridges](docs/shelf.png)

It runs the real code of the console and of the cartridges, with their pictures, their music and their texts in every language they have. It is made for playing, and for trying a cartridge while you write it: change a file, press F5, and the game starts again with the change.

![Two consoles on the cable](docs/cable.png)

## What it needs

- Windows and [Python 3](https://www.python.org/downloads/) with the packages of `requirements.txt`:

  ```
  python -m pip install -r requirements.txt
  ```

- The mods SpiffBoy and SpiffBoy SDK, from the Steam Workshop. The player ships none of their files.

## Starting it

Give it the folder that holds your mods, in one of three ways:

- Put the folder of the player in the folder of your mods and open `SpiffBoy Player.bat`.
- Drop the folder of your mods on `SpiffBoy Player.bat`.
- Write it: `python play.py "C:\Program Files (x86)\Steam\steamapps\workshop\content\108600"`

The player searches the folder and shows every mod that registers a SpiffBoy cartridge. A cartridge is known by the id of its mod and the id of its game.

## Keys

| Key | Button |
|---|---|
| Arrows or WASD | Directions |
| L or X | A |
| P or Z | B |
| Space or Enter | Start |
| Esc | Back to the shelf |

The buttons of the console can be clicked too.

| Key | Effect |
|---|---|
| F1 | Two consoles side by side, joined by the link cable |
| F2 | Next language of the game |
| F3 | On the shelf, Development or Production mods, when both are there |
| F5 | Starts the game again from its files, or searches the folder again on the shelf |
| Tab | Speeds the game up while held |
| Wheel or M | Volume |
| F12 | Saves a picture of the window in `captures` |

With two consoles, player 1 has WASD, F for A, G for B and Space for Start. Player 2 has the arrows, L for A, P for B and Enter for Start.

## Saves

Each cartridge keeps its save in `saves`, apart from the saves of Project Zomboid. With two consoles nothing is saved.

## Limits

The player shows the console alone. The items, the batteries, the sound heard by other players and the multiplayer of Project Zomboid are not there.

## Licence

See [LICENSE](LICENSE). SpiffBoy Player is an unofficial fan production, not affiliated with The Indie Stone. Project Zomboid and Spiffo belong to The Indie Stone.
