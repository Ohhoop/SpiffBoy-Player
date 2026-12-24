"""Draws the shell of the SpiffBoy around a screen, with its buttons moving, and tells which button lies under the mouse. The places are those of ShellLayout.lua, in pixels of the shell."""

import pygame

SIZE = (384, 252)
SCREEN = (102, 60, 180, 120)
DPAD = (47.5, 125.5, 72)
ROUND = {"a": (336, 157, 40), "b": (336, 95, 40)}
START = (180, 224, 24, 8)
LED = (26, 26, 8, 8)
POWER = (-4.25, 40.75, 5.5, 20.5)
VOLUME = (383, 43, 5, 22)
SLOT = (130, -3, 125, 9)
LINK = {False: ("link_empty", 56, 252, 22, 3), True: ("link_plugged", 56, 232, 22, 56)}
JACK = ("jack_empty", 322, 252, 16, 3)
CORD_FROM = (73.5, 286)
VOLUME_STEPS = 10
DIRECTIONS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}


class Casing:
    """Holds the pictures of the shell stretched to the zoom under way."""

    def __init__(self, base):
        """Reads the pictures from the media folder of SpiffBoy."""
        self.art = base / "ui" / "SpiffBoy" / "handheld"
        self.pictures = {}

    def picture(self, name, size, part=None):
        """Returns a picture of the shell, or a part of it, at a size in pixels of the window."""
        key = (name, size, part)
        if key not in self.pictures:
            source = pygame.image.load(str(self.art / (name + ".png"))).convert_alpha()
            if part:
                source = source.subsurface(part)
            shrinks = size[0] < source.get_width()
            self.pictures[key] = (pygame.transform.smoothscale if shrinks else pygame.transform.scale)(source, size)
        return self.pictures[key]

    def paste(self, target, origin, zoom, name, box, part=None):
        """Pastes a picture in a box of the shell."""
        x, y, w, h = box
        size = max(1, round(w * zoom)), max(1, round(h * zoom))
        target.blit(self.picture(name, size, part), (origin[0] + round(x * zoom), origin[1] + round(y * zoom)))

    def draw(self, target, origin, zoom, screen, buttons, volume, cabled):
        """Draws the console with its screen, the buttons held pushed in, the wheel at its volume and the cable plugged or not."""
        def paste(name, box, part=None):
            """Pastes a picture on this console."""
            self.paste(target, origin, zoom, name, box, part)

        paste("power_switch", POWER)
        paste("volume_wheel_%d" % volume, VOLUME)
        name, *box = LINK[cabled]
        paste(name, box)
        paste(JACK[0], JACK[1:])
        paste("shell", (0, 0) + SIZE)
        paste("slot_cartridge", SLOT)
        x, y, w, h = SCREEN
        target.blit(pygame.transform.scale(screen, (w * zoom, h * zoom)), (origin[0] + x * zoom, origin[1] + y * zoom))
        dx = sum(DIRECTIONS[key][0] for key in buttons if key in DIRECTIONS)
        dy = sum(DIRECTIONS[key][1] for key in buttons if key in DIRECTIONS)
        paste("dpad_%d" % ((dy + 1) * 3 + dx + 1), (DPAD[0] - DPAD[2] / 2, DPAD[1] - DPAD[2] / 2, DPAD[2], DPAD[2]))
        for key, (cx, cy, size) in ROUND.items():
            paste("button_%s_%d" % (key, key in buttons), (cx - size / 2, cy - size / 2, size, size))
        paste("button_start", START, (24 * ("start" in buttons), 0, 24, 8))
        paste("led", LED, (0, 0, 8, 8))


def buttons_at(x, y):
    """Returns the buttons under a point of the shell."""
    for key, (cx, cy, size) in ROUND.items():
        if (x - cx) ** 2 + (y - cy) ** 2 <= (size / 2) ** 2:
            return {key}
    left, top, w, h = START
    if left - 3 <= x <= left + w + 3 and top - 3 <= y <= top + h + 3:
        return {"start"}
    cell = DPAD[2] / 3
    column, row = (x - DPAD[0]) / cell, (y - DPAD[1]) / cell
    if abs(column) > 1.5 or abs(row) > 1.5:
        return set()
    found = set()
    if abs(column) > 0.5:
        found.add("right" if column > 0 else "left")
    if abs(row) > 0.5:
        found.add("down" if row > 0 else "up")
    return found


def draw_cord(target, first, second, zoom):
    """Draws the cable hanging between the plugs of two consoles."""
    a = first[0] + CORD_FROM[0] * zoom, first[1] + CORD_FROM[1] * zoom
    b = second[0] + CORD_FROM[0] * zoom, second[1] + CORD_FROM[1] * zoom
    points = []
    for i in range(41):
        f = i / 40
        points.append((a[0] + (b[0] - a[0]) * f, a[1] + 4 * f * (1 - f) * 16 * zoom))
    for width, colour in ((4 * zoom, (20, 20, 26)), (2 * zoom, (62, 62, 74))):
        for x, y in points:
            pygame.draw.circle(target, colour, (x, y), width / 2)
        pygame.draw.lines(target, colour, False, points, width)
