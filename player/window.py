"""Shows the shelf, then the consoles, reads the keyboard and the mouse, and keeps the pace of sixty ticks a second."""

import time
from pathlib import Path

import pygame

from . import casing
from .library import Library
from .painter import Painter
from .session import Session
from .shelf import Shelf
from .sound import TICK, Output, Speaker, read_loops
from .words import say

ALONE = {
    pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right",
    pygame.K_w: "up", pygame.K_s: "down", pygame.K_a: "left", pygame.K_d: "right",
    pygame.K_l: "a", pygame.K_x: "a", pygame.K_p: "b", pygame.K_z: "b", pygame.K_SPACE: "start", pygame.K_RETURN: "start",
}
FIRST = {
    pygame.K_w: "up", pygame.K_s: "down", pygame.K_a: "left", pygame.K_d: "right",
    pygame.K_f: "a", pygame.K_g: "b", pygame.K_SPACE: "start",
}
SECOND = {
    pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right",
    pygame.K_l: "a", pygame.K_p: "b", pygame.K_RETURN: "start",
}
STEPS = {pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1)}
CAPTURES = Path(__file__).resolve().parents[1] / "captures"
SHELF_SIZE = (1280, 780)
BAR = 54
MARGIN = 6
CORD = 48
GROUND = (28, 30, 36)
INK = (214, 218, 226)
ALERT = (240, 120, 96)
AHEAD = TICK * 5
FAST = 6


class Window:
    """Holds the window, the sound, the shelf and the session under way, None while the shelf shows."""

    def __init__(self, root):
        """Opens the window on the shelf of the cartridges found under a folder."""
        pygame.display.init()
        pygame.font.init()
        self.root = root
        self.language = say("game_language")
        self.screen = pygame.display.set_mode(SHELF_SIZE, pygame.RESIZABLE)
        self.font = pygame.font.SysFont("segoeui", 15)
        self.output = Output()
        self.volume = casing.VOLUME_STEPS
        self.running = True
        self.session = None
        self.search()

    def search(self):
        """Searches the folder again and shows the shelf."""
        self.library = Library(self.root)
        self.shelf = Shelf(self.library)
        pygame.display.set_caption("SpiffBoy Player")

    def close_game(self):
        """Switches the console off and goes back to the shelf."""
        self.session = None
        self.screen = pygame.display.set_mode(SHELF_SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("SpiffBoy Player")

    def open_game(self, game, cabled):
        """Opens the console in a window of its size with a cartridge."""
        wide, tall = casing.SIZE[0] + MARGIN * 2, casing.SIZE[1] + MARGIN * 2
        size = (wide * 3, tall * 3 + BAR)
        if cabled:
            size = (wide * 4, (tall + CORD) * 2 + BAR)
        self.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        pygame.display.set_caption(game.title + ", " + game.mod)
        self.start(game, cabled)

    def start(self, game, cabled):
        """Switches on one console, or two joined by a cable, with the code and the texts as they are on the disk now."""
        self.game = game
        shown = self.language if self.language in game.languages else "EN"
        self.shown = shown
        self.session = Session(self.library, game, shown, cabled)
        self.painter = Painter()
        self.casing = casing.Casing(game.base)
        self.speakers = [Speaker(read_loops(game.base)) for _ in self.session.consoles]
        self.keys = [FIRST, SECOND] if cabled else [ALONE]
        self.pressed = [set() for _ in self.keys]

    def layout(self):
        """Returns the zoom that fits the window and the top left corner of each shell."""
        count = len(self.session.consoles)
        width, height = self.screen.get_size()
        tall = casing.SIZE[1] + MARGIN * 2 + (CORD if self.session.cabled else 0)
        wide = casing.SIZE[0] + MARGIN * 2
        zoom = max(1, min(width // (wide * count), (height - BAR) // tall))
        left = (width - wide * count * zoom) // 2
        top = (height - BAR - tall * zoom) // 2
        return zoom, [(left + (wide * i + MARGIN) * zoom, top + MARGIN * zoom) for i in range(count)]

    def held(self):
        """Returns the buttons held on each console, by the keyboard or under the mouse."""
        down = pygame.key.get_pressed()
        held = [{button for key, button in keys.items() if down[key]} for keys in self.keys]
        if pygame.mouse.get_pressed()[0]:
            for buttons, clicked in zip(held, self.clicked(pygame.mouse.get_pos())):
                buttons |= clicked
        return held

    def clicked(self, point):
        """Returns the buttons of each console under a point of the window."""
        zoom, origins = self.layout()
        return [casing.buttons_at((point[0] - x) / zoom, (point[1] - y) / zoom) for x, y in origins]

    def turn(self, volume):
        """Turns the volume wheel to a step."""
        self.volume = max(0, min(casing.VOLUME_STEPS, volume))
        self.output.volume = self.volume / casing.VOLUME_STEPS

    def command(self, key):
        """Does what a key of the window asks while a console runs."""
        cabled = self.session.cabled
        if key == pygame.K_ESCAPE:
            self.close_game()
        elif key == pygame.K_F1:
            self.open_game(self.game, not cabled)
        elif key == pygame.K_F2:
            languages = self.game.languages
            self.language = languages[(languages.index(self.shown) + 1) % len(languages)]
            self.start(self.game, cabled)
        elif key == pygame.K_F5:
            self.start(self.game, cabled)
        elif key == pygame.K_m:
            self.turn(0 if self.volume else casing.VOLUME_STEPS)
        elif key == pygame.K_F12:
            CAPTURES.mkdir(exist_ok=True)
            pygame.image.save(self.screen, str(CAPTURES / (self.game.key + time.strftime("_%Y%m%d_%H%M%S.png"))))

    def shelf_event(self, event):
        """Reads the keyboard and the mouse on the shelf."""
        chosen = None
        if event.type == pygame.KEYDOWN:
            if event.key in STEPS:
                self.shelf.move(*STEPS[event.key])
            elif event.key == pygame.K_F3:
                self.shelf.swap()
            elif event.key == pygame.K_F5:
                self.search()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_l, pygame.K_x):
                chosen = self.shelf.game()
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.shelf.at(event.pos) is not None:
            self.shelf.chosen = self.shelf.at(event.pos)
            chosen = self.shelf.game()
        elif event.type == pygame.MOUSEWHEEL:
            self.shelf.move(0, -event.y)
        if chosen:
            self.open_game(chosen, False)

    def console_event(self, event):
        """Reads the keyboard and the mouse while a console runs."""
        if event.type == pygame.MOUSEWHEEL:
            self.turn(self.volume + event.y)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for pressed, clicked in zip(self.pressed, self.clicked(event.pos)):
                pressed |= clicked
        elif event.type == pygame.KEYDOWN:
            for keys, pressed in zip(self.keys, self.pressed):
                if event.key in keys:
                    pressed.add(keys[event.key])
            self.command(event.key)

    def events(self):
        """Reads the window, the keyboard and the mouse."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.session:
                self.console_event(event)
            else:
                self.shelf_event(event)

    def tick(self, heard):
        """Plays one tick of the session and its sound when it is heard."""
        self.session.tick(list(zip(self.held(), self.pressed)))
        self.pressed = [set() for _ in self.keys]
        sound = sum(speaker.tick(self.session.voices(i)) for i, speaker in enumerate(self.speakers))
        if heard:
            self.output.push(sound)

    def play(self):
        """Plays the ticks the sound card waits for, more of them while Tab is held."""
        fast = pygame.key.get_pressed()[pygame.K_TAB]
        while self.output.waiting() < AHEAD:
            for i in range(FAST if fast else 1):
                self.tick(i == 0)

    def draw_consoles(self):
        """Draws each console in its shell, the cable between two of them, and the keys under them."""
        zoom, origins = self.layout()
        cabled = self.session.cabled
        self.screen.fill(GROUND)
        if cabled:
            casing.draw_cord(self.screen, *origins, zoom)
        held = self.held()
        for i, origin in enumerate(origins):
            picture = self.painter.paint(self.session.frame(i))
            self.casing.draw(self.screen, origin, zoom, picture, held[i], self.volume, cabled)
        mode = say("one" if cabled else "two")
        crash = self.session.crash()
        first = say("crash", text=crash) if crash else say("cabled" if cabled else "alone")
        width, height = self.screen.get_size()
        for i, line in enumerate((first, say("tools", mode=mode, language=self.shown))):
            text = self.font.render(line, True, ALERT if crash and i == 0 else INK)
            self.screen.blit(text, ((width - text.get_width()) // 2, height - BAR + 6 + i * 22))

    def step(self):
        """Reads the player, plays what is due and draws the window once."""
        self.events()
        if self.session:
            self.play()
        if self.session:
            self.draw_consoles()
        else:
            self.shelf.draw(self.screen)
        pygame.display.flip()

    def run(self):
        """Runs until the window closes."""
        clock = pygame.time.Clock()
        while self.running:
            self.step()
            clock.tick(60)
        self.output.close()
        pygame.quit()
