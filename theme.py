"""Colours for the whole app, in a dark set and a light set.

The app opens dark. ``apply("light")`` swaps every colour below and
``toggle()`` flips between the two. Screens read ``theme.X`` while they draw,
so a swap shows on the next frame without rebuilding anything.
"""

CANVAS_W = 1280
CANVAS_H = 800

DARK = {
    "BG": (11, 13, 17),
    "BG_TOP": (19, 23, 29),
    "BG_BOTTOM": (8, 10, 13),
    "PANEL": (23, 27, 33),
    "PANEL_LIGHT": (33, 39, 47),
    "FIELD": (17, 20, 25),
    "LINE": (56, 64, 76),
    "LINE_SOFT": (40, 46, 55),
    "TEXT": (238, 242, 247),
    "MUTED": (156, 168, 182),
    "FAINT": (104, 116, 130),
    "AMBER": (255, 183, 3),
    "AMBER_DEEP": (198, 132, 0),
    "ACCENT": (255, 183, 3),
    "CREAM": (255, 241, 214),
    "GREEN": (126, 217, 143),
    "RED": (255, 107, 107),
    "RED_DARK": (74, 26, 26),
    "CARD_TOP": (26, 31, 38),
    "CARD_BOTTOM": (20, 24, 30),
    "CARD_TEXT": (16, 22, 28),
    "CARD_SUBTEXT": (34, 46, 56),
    "BADGE_TEXT": (238, 242, 247),
    "BADGE_ON": (16, 20, 24),
    "SCENE_BG": (14, 17, 21),
    "WALL_TOP": (24, 29, 35),
    "WALL_BOTTOM": (38, 45, 54),
    "WALL_LINE": (35, 42, 49),
    "WALL_TRIM": (54, 63, 72),
    "CLOCK_FACE": (18, 22, 26),
    "CLOCK_RING": (70, 80, 90),
    "BOARD_TOP": (31, 38, 46),
    "BOARD_BOTTOM": (24, 30, 37),
    "BOARD_LINE": (72, 82, 96),
    "DOOR_FILL": (20, 24, 28),
    "DOOR_LINE": (74, 88, 100),
    "FLOOR_TOP": (36, 43, 51),
    "FLOOR_BOTTOM": (26, 31, 37),
    "FLOOR_LINE": (31, 37, 43),
    "FLOOR_EDGE": (60, 70, 80),
    "CHAIR_BACK": (46, 54, 62),
    "CHAIR_SEAT": (56, 65, 74),
    "CHAIR_LEG": (40, 47, 54),
    "BED_FRAME": (86, 96, 108),
    "BED_LEG": (70, 80, 92),
    "BED_WHEEL": (52, 60, 70),
    "STAND": (58, 66, 76),
    "MONITOR": (12, 16, 20),
    "MONITOR_LINE": (66, 76, 88),
    "CHIP": (44, 52, 60),
    "LAMP": (54, 62, 72),
    "VEIL": (8, 6, 5, 200),
    "RESULT_TOP": (30, 36, 44),
    "RESULT_BOTTOM": (22, 27, 33),
    "VIGNETTE": 110,
}

LIGHT = {
    "BG": (244, 247, 250),
    "BG_TOP": (246, 248, 251),
    "BG_BOTTOM": (228, 234, 240),
    "PANEL": (255, 255, 255),
    "PANEL_LIGHT": (238, 243, 248),
    "FIELD": (233, 239, 245),
    "LINE": (196, 206, 218),
    "LINE_SOFT": (219, 226, 235),
    "TEXT": (24, 32, 42),
    "MUTED": (74, 86, 102),
    "FAINT": (112, 124, 140),
    "AMBER": (255, 183, 3),
    "AMBER_DEEP": (198, 132, 0),
    "ACCENT": (150, 94, 0),
    "CREAM": (255, 241, 214),
    "GREEN": (22, 118, 58),
    "RED": (198, 44, 44),
    "RED_DARK": (250, 226, 226),
    "CARD_TOP": (255, 255, 255),
    "CARD_BOTTOM": (240, 244, 249),
    "CARD_TEXT": (16, 22, 28),
    "CARD_SUBTEXT": (34, 46, 56),
    "BADGE_TEXT": (246, 249, 252),
    "BADGE_ON": (16, 20, 24),
    "SCENE_BG": (231, 236, 241),
    "WALL_TOP": (238, 242, 246),
    "WALL_BOTTOM": (216, 224, 232),
    "WALL_LINE": (224, 230, 236),
    "WALL_TRIM": (196, 206, 216),
    "CLOCK_FACE": (253, 254, 255),
    "CLOCK_RING": (154, 166, 180),
    "BOARD_TOP": (255, 255, 255),
    "BOARD_BOTTOM": (240, 244, 249),
    "BOARD_LINE": (202, 212, 224),
    "DOOR_FILL": (206, 215, 225),
    "DOOR_LINE": (150, 162, 176),
    "FLOOR_TOP": (226, 232, 239),
    "FLOOR_BOTTOM": (210, 218, 227),
    "FLOOR_LINE": (205, 213, 222),
    "FLOOR_EDGE": (184, 194, 206),
    "CHAIR_BACK": (188, 200, 214),
    "CHAIR_SEAT": (170, 184, 200),
    "CHAIR_LEG": (150, 162, 176),
    "BED_FRAME": (150, 162, 176),
    "BED_LEG": (140, 152, 166),
    "BED_WHEEL": (120, 132, 146),
    "STAND": (150, 162, 176),
    "MONITOR": (38, 46, 56),
    "MONITOR_LINE": (110, 122, 136),
    "CHIP": (238, 243, 248),
    "LAMP": (176, 186, 198),
    "VEIL": (243, 246, 250, 210),
    "RESULT_TOP": (255, 255, 255),
    "RESULT_BOTTOM": (241, 245, 250),
    "VIGNETTE": 40,
}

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

TRIAGE = {
    1: (222, 78, 78),
    2: (232, 154, 46),
    3: (74, 176, 118),
}

MODE = "dark"


def apply(mode):
    """Switch every colour in this module to the dark or the light set."""
    global MODE
    MODE = "light" if mode == "light" else "dark"
    globals().update(LIGHT if MODE == "light" else DARK)


def toggle():
    """Flip between dark and light and return the new mode."""
    apply("light" if MODE == "dark" else "dark")
    return MODE


def patient_color(index):
    return GUESTS[index % len(GUESTS)]


def shade(color, amount):
    return tuple(max(0, min(255, int(channel + amount))) for channel in color)


def mix(first, second, factor):
    return tuple(int(a + (b - a) * factor) for a, b in zip(first, second))


apply(MODE)
