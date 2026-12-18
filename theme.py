"""Colours and sizes for the emergency department."""

BG = (11, 13, 17)
PANEL = (23, 27, 33)
PANEL_LIGHT = (33, 39, 47)
FIELD = (17, 20, 25)
LINE = (56, 64, 76)
LINE_SOFT = (40, 46, 55)

TEXT = (238, 242, 247)
MUTED = (156, 168, 182)
FAINT = (104, 116, 130)

AMBER = (255, 183, 3)
AMBER_DEEP = (198, 132, 0)
CREAM = (255, 241, 214)
GREEN = (126, 217, 143)
RED = (255, 107, 107)
RED_DARK = (74, 26, 26)

WOOD = (122, 84, 53)
WOOD_DARK = (86, 58, 36)
WOOD_LIGHT = (150, 106, 68)
TILE = (26, 31, 37)
TILE_LINE = (32, 38, 45)
FLOOR = (33, 39, 46)
FLOOR_LINE = (28, 33, 39)

GUESTS = [
    (86, 178, 214),
    (118, 200, 138),
    (232, 158, 74),
    (219, 122, 160),
    (152, 132, 214),
    (226, 116, 110),
    (120, 196, 196),
    (206, 176, 96),
    (140, 168, 226),
    (196, 140, 196),
]

CANVAS_W = 1280
CANVAS_H = 800


def patient_color(index):
    return GUESTS[index % len(GUESTS)]


def shade(color, amount):
    """Lighten with a positive amount, darken with a negative one."""
    return tuple(max(0, min(255, int(channel + amount))) for channel in color)


def mix(first, second, factor):
    return tuple(int(a + (b - a) * factor) for a, b in zip(first, second))

TRIAGE = {
    1: (222, 78, 78),
    2: (232, 154, 46),
    3: (74, 176, 118),
}
