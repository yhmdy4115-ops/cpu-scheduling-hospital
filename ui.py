import pygame

import text as textlib
import theme

UI_FONT = "segoeui,trebuchetms,verdana,dejavusans,liberationsans,arial"
MONO_FONT = "consolas,dejavusansmono,couriernew,liberationmono"
# The first font here that really draws Arabic is used for the Arabic parts of
# a line; the Latin parts keep the normal interface font.
ARABIC_FONTS = ["segoeui", "tahoma", "arial", "dejavusans", "notosansarabic", "amiri",
                "freesans", "liberationsans"]

NO_ARABIC_FONT = ("No font with Arabic letters was found on this computer. "
                  "Install one, for example Noto Naskh Arabic.")

# When Arabic is on, the whole layout is mirrored left to right: every shape is
# drawn at the mirrored x, and every piece of text is drawn with the mirrored
# anchor so it stays inside its own panel and reads from the right.
RTL = False

ANCHOR_FLIP = {
    "topleft": "topright",
    "topright": "topleft",
    "midleft": "midright",
    "midright": "midleft",
    "bottomleft": "bottomright",
    "bottomright": "bottomleft",
}


def set_rtl(value):
    global RTL
    RTL = bool(value)


# Everything is laid out in a 1280x800 space and drawn multiplied by SCALE, so
# the interface is as large as the screen allows while every letter is drawn at
# the real size instead of being stretched.
SCALE = 1.0


def set_scale(value):
    global SCALE
    SCALE = max(0.5, float(value))


def scaled(value):
    return int(round(value * SCALE))


def scaled_point(point):
    return (int(round(point[0] * SCALE)), int(round(point[1] * SCALE)))


def scaled_rect(rectangle):
    rectangle = pygame.Rect(rectangle)
    return pygame.Rect(int(round(rectangle.x * SCALE)), int(round(rectangle.y * SCALE)),
                       max(1, int(round(rectangle.width * SCALE))),
                       max(1, int(round(rectangle.height * SCALE))))


def scaled_width(width):
    return max(1, int(round(width * SCALE)))


def full_surface():
    """A transparent surface the size of the real canvas."""
    return pygame.Surface((scaled(theme.CANVAS_W), scaled(theme.CANVAS_H)), pygame.SRCALPHA)


def mirror_x(x):
    return theme.CANVAS_W - x if RTL else x


def mirror_point(point):
    return (mirror_x(point[0]), point[1])


def mirror_rect(rectangle):
    rectangle = pygame.Rect(rectangle)
    if not RTL:
        return rectangle
    return pygame.Rect(theme.CANVAS_W - rectangle.x - rectangle.width, rectangle.y,
                       rectangle.width, rectangle.height)


def mirror_points(points):
    return [mirror_point(point) for point in points] if RTL else points


def rect(surface, color, rectangle, width=0, **kwargs):
    if "border_radius" in kwargs and kwargs["border_radius"]:
        kwargs["border_radius"] = scaled(kwargs["border_radius"])
    pygame.draw.rect(surface, color, scaled_rect(mirror_rect(rectangle)),
                     scaled_width(width) if width else 0, **kwargs)


def line(surface, color, start, end, width=1):
    pygame.draw.line(surface, color, scaled_point(mirror_point(start)),
                     scaled_point(mirror_point(end)), scaled_width(width))


def lines(surface, color, closed, points, width=1):
    pygame.draw.lines(surface, color, closed,
                      [scaled_point(point) for point in mirror_points(points)], scaled_width(width))


def circle(surface, color, center, radius, width=0, **kwargs):
    pygame.draw.circle(surface, color, scaled_point(mirror_point(center)), scaled(radius),
                       scaled_width(width) if width else 0, **kwargs)


def ellipse(surface, color, rectangle, width=0):
    pygame.draw.ellipse(surface, color, scaled_rect(mirror_rect(rectangle)),
                        scaled_width(width) if width else 0)


def polygon(surface, color, points, width=0):
    pygame.draw.polygon(surface, color, [scaled_point(point) for point in mirror_points(points)],
                        scaled_width(width) if width else 0)


def arc(surface, color, rectangle, start_angle, stop_angle, width=1):
    pygame.draw.arc(surface, color, scaled_rect(mirror_rect(rectangle)), start_angle, stop_angle,
                    scaled_width(width))


def _scaled_image(image):
    if abs(SCALE - 1.0) < 0.001:
        return image
    return pygame.transform.smoothscale(
        image, (max(1, int(round(image.get_width() * SCALE))),
                max(1, int(round(image.get_height() * SCALE)))))


def blit(surface, image, position):
    """Blit an image at a layout position, mirrored when Arabic is on."""
    image = _scaled_image(image)
    if isinstance(position, pygame.Rect):
        surface.blit(image, scaled_rect(mirror_rect(position)))
    elif RTL:
        surface.blit(image, (scaled(mirror_x(position[0])) - image.get_width(),
                             scaled(position[1])))
    else:
        surface.blit(image, scaled_point(position))


def has_arabic_glyphs(font):
    """True when the font really draws Arabic, not an empty box.

    pygame returns metrics for any character, so the test is to draw one
    Arabic letter and compare it with a character no font has.
    """
    try:
        letter = font.render("ع", True, (255, 255, 255))
        missing = font.render("\ue000", True, (255, 255, 255))
    except Exception:
        return False
    if letter.get_size() == missing.get_size():
        return pygame.image.tobytes(letter, "RGB") != pygame.image.tobytes(missing, "RGB")
    return letter.get_width() > 0 and letter.get_width() != missing.get_width()


class Fonts:
    def __init__(self):
        self.cache = {}
        self.arabic_family = None

    def arabic(self):
        if self.arabic_family is None:
            self.arabic_family = ""
            for family in ARABIC_FONTS:
                font = pygame.font.SysFont(family, 20)
                if has_arabic_glyphs(font):
                    self.arabic_family = family
                    break
        return self.arabic_family

    def get(self, size, bold=False, mono=False, arabic=False):
        size = max(6, int(round(size * SCALE)))
        key = (size, bold, mono, arabic)
        if key not in self.cache:
            if arabic:
                family = self.arabic()
                if not family:
                    # No Arabic font on this machine. The interface stays in
                    # English and never asks for this font (see App.lang_label),
                    # so this is only a safety net: draw with the normal font
                    # instead of taking the window down.
                    family = MONO_FONT if mono else UI_FONT
                self.cache[key] = pygame.font.SysFont(family, size, bold=bold)
            else:
                name = MONO_FONT if mono else UI_FONT
                self.cache[key] = pygame.font.SysFont(name, size, bold=bold)
        return self.cache[key]


NEUTRAL = " \t"


def is_arabic_char(character):
    return textlib.has_arabic(character)


class Text:

    def __init__(self, fonts):
        self.fonts = fonts

    def runs(self, message, size, bold, mono):
        """Split a line into runs, each with the font that can draw it.

        A font with Arabic letters usually has no Latin ones, and the other
        way round, so a line like "Enter يبدأ، و Tab" is drawn in pieces.
        """
        arabic = self.fonts.get(size, bold, mono, arabic=True) if textlib.has_arabic(message) else None
        base = self.fonts.get(size, bold, mono)
        pieces = []
        for character in message:
            if arabic is not None and is_arabic_char(character):
                font = arabic
            elif pieces and pieces[-1][0] is arabic and character in NEUTRAL:
                font = arabic
            else:
                font = base
            if pieces and pieces[-1][0] is font:
                pieces[-1][1].append(character)
            else:
                pieces.append([font, [character]])
        return [(font, "".join(characters)) for font, characters in pieces]

    def render(self, message, size, bold, mono, color):
        pieces = [(font, font.render(run, True, color))
                  for font, run in self.runs(message, size, bold, mono)]
        ascent = max(font.get_ascent() for font, _ in pieces)
        height = max(ascent - font.get_ascent() + image.get_height() for font, image in pieces)
        width = sum(image.get_width() for _, image in pieces)
        surface = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
        x = 0
        for font, image in pieces:
            surface.blit(image, (x, ascent - font.get_ascent()))
            x += image.get_width()
        return surface

    def draw(self, surface, message, position, size=15, color=None, bold=False,
             mono=False, anchor="topleft", alpha=255):
        if color is None:
            color = theme.TEXT
        image = self.render(textlib.shape(message), size, bold, mono, color)
        if alpha < 255:
            image.set_alpha(alpha)
        if RTL:
            position = mirror_point(position)
            anchor = ANCHOR_FLIP.get(anchor, anchor)
        image_rect = image.get_rect(**{anchor: scaled_point(position)})
        surface.blit(image, image_rect)
        return image_rect

    def heading(self, surface, label, position, width=None, color=None):
        if color is None:
            color = theme.FAINT
        image_rect = self.draw(surface, label.upper() if not textlib.rtl() else label,
                               position, size=11, color=color, bold=True)
        if width:
            y = image_rect.bottom / SCALE + 7
            if RTL:
                line(surface, theme.LINE_SOFT, (theme.CANVAS_W - position[0], y),
                     (theme.CANVAS_W - position[0] - width, y))
            else:
                line(surface, theme.LINE_SOFT, (position[0], y), (position[0] + width, y))
        return image_rect

    def width(self, message, size=15, bold=False, mono=False):
        return sum(font.size(run)[0] for font, run in
                   self.runs(textlib.shape(message), size, bold, mono)) / SCALE

    def wrap(self, message, width, size=15, bold=False, mono=False):
        lines = []
        for paragraph in message.split("\n"):
            words = paragraph.split(" ")
            current = ""
            for word in words:
                candidate = (current + " " + word).strip()
                if self.width(candidate, size, bold, mono) <= width or not current:
                    current = candidate
                else:
                    lines.append(current)
                    current = word
            lines.append(current)
        return lines


def rounded(surface, rectangle, radius, color, border=0, border_color=None):
    rectangle = scaled_rect(mirror_rect(rectangle))
    radius = scaled(radius)
    pygame.draw.rect(surface, color, rectangle, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rectangle, width=scaled_width(border),
                         border_radius=radius)


def shadow(surface, rectangle, radius, spread=4, alpha=90):
    rectangle = scaled_rect(mirror_rect(rectangle))
    spread = scaled(spread)
    layer = pygame.Surface((rectangle.width + spread * 2, rectangle.height + spread * 2),
                           pygame.SRCALPHA)
    pygame.draw.rect(layer, (0, 0, 0, alpha),
                     pygame.Rect(spread, spread, rectangle.width, rectangle.height),
                     border_radius=scaled(radius))
    surface.blit(layer, (rectangle.x - spread, rectangle.y - spread))


class Button:
    def __init__(self, rect, label, action, style="primary", size=16):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.style = style
        self.size = size
        self.hover = False
        self.enabled = True

    def handle(self, event):
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.action:
                    self.action()
                return True
        return False

    def draw(self, surface, text):
        if self.style == "primary":
            fill = theme.shade(theme.AMBER, -18) if self.hover else theme.AMBER
            label_color = (38, 28, 8)
            border = None
        elif self.style == "ghost":
            fill = theme.PANEL_LIGHT if self.hover else theme.PANEL
            label_color = theme.TEXT
            border = theme.LINE
        else:
            fill = theme.PANEL_LIGHT if self.hover else theme.FIELD
            label_color = theme.MUTED
            border = theme.LINE_SOFT
        if not self.enabled:
            fill = theme.PANEL
            label_color = theme.FAINT
        rounded(surface, self.rect, 8, fill, 1 if border else 0, border)
        text.draw(surface, textlib.T(self.label), self.rect.center, size=self.size,
                  color=label_color, bold=True, anchor="center")


class TextField:

    def __init__(self, rect, value="", limit=4, size=15, align="center"):
        self.rect = pygame.Rect(rect)
        self.value = value
        self.limit = limit
        self.size = size
        self.align = align
        self.focused = False
        self.caret = 0.0

    def set_value(self, value):
        self.value = str(value)[: self.limit]

    def handle(self, event):
        if event.type == pygame.KEYDOWN and self.focused:
            if event.key == pygame.K_BACKSPACE:
                self.value = self.value[:-1]
                return True
            if event.unicode and event.unicode.isdigit() and len(self.value) < self.limit:
                self.value += event.unicode
                return True
        return False

    def draw(self, surface, text, error=False):
        border = theme.RED if error else (theme.AMBER if self.focused else theme.LINE)
        rounded(surface, self.rect, 6, theme.FIELD, 1, border)
        color = theme.TEXT if self.value else theme.FAINT
        anchor = "midleft" if self.align == "left" else "center"
        position = (self.rect.x + 10, self.rect.centery) if self.align == "left" else self.rect.center
        text.draw(surface, self.value or "0", position, size=self.size, color=color,
                  mono=True, anchor=anchor)


def panel(surface, rectangle, fill=None, border=None, radius=12):
    rounded(surface, rectangle, radius, theme.PANEL if fill is None else fill, 1,
            theme.LINE if border is None else border)


def progress(surface, rectangle, fraction, color, back=theme.FIELD):
    rounded(surface, rectangle, rectangle.height // 2, back)
    width = int(rectangle.width * max(0.0, min(1.0, fraction)))
    if width > 2:
        rounded(surface, pygame.Rect(rectangle.x, rectangle.y, width, rectangle.height),
                rectangle.height // 2, color)


def vgradient(surface, rectangle, top_color, bottom_color, radius=0):
    rectangle = scaled_rect(mirror_rect(rectangle))
    layer = pygame.Surface((rectangle.width, rectangle.height), pygame.SRCALPHA)
    for y in range(rectangle.height):
        factor = y / float(max(1, rectangle.height - 1))
        pygame.draw.line(layer, mix(top_color, bottom_color, factor), (0, y), (rectangle.width, y))
    if radius:
        mask = pygame.Surface((rectangle.width, rectangle.height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=scaled(radius))
        layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(layer, rectangle.topleft)


def mix(first, second, factor):
    return tuple(int(a + (b - a) * factor) for a, b in zip(first, second))


def light_pool(surface, center, radius, color=(255, 214, 150), alpha=26):
    center = scaled_point(mirror_point(center))
    radius = scaled(radius)
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    steps = 7
    for step in range(steps, 0, -1):
        r = int(radius * step / float(steps))
        fade = int(alpha * (1 - step / float(steps + 1)))
        pygame.draw.circle(glow, color + (fade,), (radius, radius), r)
    surface.blit(glow, (center[0] - radius, center[1] - radius))


def vignette(surface, rectangle, strength=120):
    rectangle = scaled_rect(mirror_rect(rectangle))
    layer = pygame.Surface((rectangle.width, rectangle.height), pygame.SRCALPHA)
    edge = pygame.Surface((rectangle.width, rectangle.height), pygame.SRCALPHA)
    edge.fill((0, 0, 0, strength))
    inner = pygame.Rect(0, 0, rectangle.width, rectangle.height).inflate(-rectangle.width // 3,
                                                                       -rectangle.height // 3)
    pygame.draw.rect(edge, (0, 0, 0, 0), inner, border_radius=scaled(40))
    for step in range(12):
        fade = int(strength * (1 - step / 12.0) * 0.5)
        pygame.draw.rect(layer, (0, 0, 0, fade),
                         pygame.Rect(0, 0, rectangle.width, rectangle.height).inflate(
                             -scaled(step * 14), -scaled(step * 14)),
                         border_radius=scaled(30), width=scaled_width(10))
    surface.blit(layer, rectangle.topleft)
