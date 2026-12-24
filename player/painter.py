"""Paints the draw calls of a console on a picture of the screen."""

import math

import pygame

SIZE = (180, 120)
CACHE_LIMIT = 6000


class Painter:
    """Keeps the pictures of the cartridge and their coloured cuts between two frames."""

    def __init__(self):
        """Starts with no picture read."""
        self.pictures = {}
        self.cuts = {}

    def picture(self, file):
        """Returns the picture of a file, read once."""
        if file not in self.pictures:
            self.pictures[file] = pygame.image.load(file).convert_alpha()
        return self.pictures[file]

    def cut(self, file, area, size, colour):
        """Returns a part of a picture stretched to a size and painted in a colour."""
        key = (file, area, size, colour)
        if key not in self.cuts:
            if len(self.cuts) > CACHE_LIMIT:
                self.cuts.clear()
            source = self.picture(file)
            part = pygame.Surface(area[2:], pygame.SRCALPHA)
            part.blit(source, (0, 0), area)
            if size != area[2:]:
                part = pygame.transform.scale(part, size)
            part.fill(colour, special_flags=pygame.BLEND_RGBA_MULT)
            self.cuts[key] = part
        return self.cuts[key]

    def paint(self, calls):
        """Returns the screen after the draw calls of a frame."""
        screen = pygame.Surface(SIZE)
        for call in calls:
            kind = call[0]
            if kind == "R":
                _, x, y, w, h, a, r, g, b = call
                self.rect(screen, x, y, w, h, shade(r, g, b, a))
            elif kind == "S":
                _, file, sx, sy, sw, sh, x, y, w, h, a, r, g, b = call
                area = tuple(round(v) for v in (sx, sy, sw, sh))
                screen.blit(self.cut(file, area, whole(w, h), shade(r, g, b, a)), (round(x), round(y)))
            elif kind == "T":
                _, file, x, y, w, h, a, r, g, b = call
                area = (0, 0) + self.picture(file).get_size()
                screen.blit(self.cut(file, area, whole(w, h), shade(r, g, b, a)), (round(x), round(y)))
            elif kind == "P":
                self.turned(screen, call)
        return screen

    def rect(self, screen, x, y, w, h, colour):
        """Fills a rectangle, mixed with what lies under it when it is not solid."""
        if colour[3] == 255:
            screen.fill(colour, (round(x), round(y)) + whole(w, h))
            return
        layer = pygame.Surface(whole(w, h), pygame.SRCALPHA)
        layer.fill(colour)
        screen.blit(layer, (round(x), round(y)))

    def turned(self, screen, call):
        """Paints a whole picture turned around its centre."""
        _, file, x1, y1, x2, y2, x3, y3, x4, y4, r, g, b, a = call
        size = whole(math.hypot(x2 - x1, y2 - y1), math.hypot(x4 - x1, y4 - y1))
        flat = self.cut(file, (0, 0) + self.picture(file).get_size(), size, shade(r, g, b, a))
        out = pygame.transform.rotate(flat, -math.degrees(math.atan2(y2 - y1, x2 - x1)))
        screen.blit(out, out.get_rect(center=((x1 + x2 + x3 + x4) / 4, (y1 + y2 + y3 + y4) / 4)))


def shade(r, g, b, a):
    """Returns a colour given from 0 to 1 as whole numbers from 0 to 255."""
    return tuple(round(value * 255) for value in (r, g, b, a))


def whole(w, h):
    """Returns a size in whole pixels, at least one each way."""
    return max(1, round(w)), max(1, round(h))
