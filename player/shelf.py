"""Shows the cartridges found, each with its label, and lets the player choose one."""

import pygame

from .words import say

COLUMNS = 6
CARD = (186, 152)
LABEL = (43, 142, 595, 453)
GAP = 20
TOP = 64
GROUND = (28, 30, 36)
INK = (236, 238, 244)
SOFT = (150, 156, 170)
CHOSEN = (246, 190, 70)
PAPER = (222, 214, 190)


class Shelf:
    """Holds the cartridges in view, the one chosen and their pictures."""

    def __init__(self, library):
        """Shows the Development cartridges first when there are some."""
        self.library = library
        self.front = pygame.image.load(str(library.kit / "tools" / "cartridge" / "blank_front.png")).convert_alpha()
        self.big = pygame.font.SysFont("segoeui", 24, bold=True)
        self.font = pygame.font.SysFont("segoeui", 16, bold=True)
        self.small = pygame.font.SysFont("segoeui", 13)
        self.cards = {}
        self.dev = any(game.dev for game in library.games)
        self.both = self.dev and not all(game.dev for game in library.games)
        self.chosen = 0
        self.scroll = 0
        self.boxes = []

    def games(self):
        """Returns the cartridges in view: those of the Development mods or of the Production ones."""
        return [game for game in self.library.games if game.dev == self.dev]

    def game(self):
        """Returns the cartridge chosen, or None when there is none in view."""
        games = self.games()
        return games[self.chosen] if games else None

    def swap(self):
        """Goes from the Development cartridges to the Production ones and back, on the same game when it is there."""
        if not self.both:
            return
        before = self.game()
        self.dev = not self.dev
        places = [i for i, game in enumerate(self.games()) if before and game.id == before.id]
        self.chosen = places[0] if places else 0

    def move(self, dx, dy):
        """Moves the choice on the shelf."""
        target = self.chosen + dx + dy * COLUMNS
        if 0 <= target < len(self.games()):
            self.chosen = target

    def at(self, point):
        """Returns the place of the cartridge under a point of the window, or None."""
        return next((i for i, box in self.boxes if box.collidepoint(point)), None)

    def card(self, game):
        """Returns the picture of a cartridge wearing its label, its title on paper when it has none."""
        if game.key not in self.cards:
            front = self.front.copy()
            box = pygame.Rect(LABEL[0], LABEL[1], LABEL[2] - LABEL[0], LABEL[3] - LABEL[1])
            if game.label:
                front.blit(pygame.transform.smoothscale(pygame.image.load(str(game.label)).convert_alpha(), box.size), box)
            else:
                front.fill(PAPER, box)
                title = pygame.transform.scale_by(self.big.render(game.title, True, GROUND), 2)
                front.blit(title, title.get_rect(center=box.center))
            scale = min(CARD[0] / front.get_width(), CARD[1] / front.get_height())
            self.cards[game.key] = pygame.transform.smoothscale_by(front, scale)
        return self.cards[game.key]

    def draw(self, screen):
        """Draws the shelf, the cartridge chosen framed, its title and its ids under each."""
        width, height = screen.get_size()
        screen.fill(GROUND)
        games = self.games()
        cell = CARD[0] + GAP, CARD[1] + 58
        left = (width - cell[0] * COLUMNS + GAP) // 2
        row = self.chosen // COLUMNS
        shown = max(1, (height - TOP - 40) // cell[1])
        self.scroll = max(row - shown + 1, min(self.scroll, row))
        self.boxes = []
        for i, game in enumerate(games):
            line = i // COLUMNS - self.scroll
            if not 0 <= line < shown:
                continue
            box = pygame.Rect(left + i % COLUMNS * cell[0], TOP + line * cell[1], CARD[0], CARD[1] + 44)
            self.boxes.append((i, box))
            if i == self.chosen:
                pygame.draw.rect(screen, CHOSEN, box.inflate(12, 8), 3, border_radius=8)
            card = self.card(game)
            screen.blit(card, card.get_rect(center=(box.centerx, box.top + CARD[1] // 2)))
            for text, font, ink, y in ((game.title, self.font, INK, CARD[1] + 2), (game.mod + " : " + game.id, self.small, SOFT, CARD[1] + 24)):
                picture = font.render(text, True, ink)
                screen.blit(picture, picture.get_rect(midtop=(box.centerx, box.top + y)))
        title = self.big.render(say("development" if self.dev else "production", count=len(games)), True, INK)
        screen.blit(title, (left, 16))
        hint = self.small.render(say("shelf") + (say("swap") if self.both else ""), True, SOFT)
        screen.blit(hint, hint.get_rect(midbottom=(width // 2, height - 10)))
