"""Small drawing and input helpers: fonts, buttons, text fields, panels."""

import pygame

import theme

UI_FONT = "segoeui,trebuchetms,verdana,dejavusans,liberationsans,arial"
MONO_FONT = "consolas,dejavusansmono,couriernew,liberationmono"


class Fonts:
    def __init__(self):
        self.cache = {}

    def get(self, size, bold=False, mono=False):
        key = (size, bold, mono)
        if key not in self.cache:
            name = MONO_FONT if mono else UI_FONT
            self.cache[key] = pygame.font.SysFont(name, size, bold=bold)
        return self.cache[key]


class Text:
    """Draws strings with a cached font and returns the rect it used."""

    def __init__(self, fonts):
        self.fonts = fonts

    def draw(self, surface, message, position, size=15, color=theme.TEXT, bold=False,
             mono=False, anchor="topleft", alpha=255):
        font = self.fonts.get(size, bold, mono)
        image = font.render(message, True, color)
        if alpha < 255:
            image.set_alpha(alpha)
        rect = image.get_rect(**{anchor: position})
        surface.blit(image, rect)
        return rect

    def heading(self, surface, label, position, width=None, color=theme.FAINT):
        rect = self.draw(surface, label.upper(), position, size=11, color=color, bold=True)
        if width:
            pygame.draw.line(surface, theme.LINE_SOFT, (position[0], rect.bottom + 7),
                             (position[0] + width, rect.bottom + 7))
        return rect

    def width(self, message, size=15, bold=False, mono=False):
        return self.fonts.get(size, bold, mono).size(message)[0]

    def wrap(self, message, width, size=15, bold=False, mono=False):
        font = self.fonts.get(size, bold, mono)
        lines = []
        for paragraph in message.split("\n"):
            words = paragraph.split(" ")
            line = ""
            for word in words:
                candidate = (line + " " + word).strip()
                if font.size(candidate)[0] <= width or not line:
                    line = candidate
                else:
                    lines.append(line)
                    line = word
            lines.append(line)
        return lines


def rounded(surface, rect, radius, color, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, width=border, border_radius=radius)


def shadow(surface, rect, radius, spread=4, alpha=90):
    layer = pygame.Surface((rect.width + spread * 2, rect.height + spread * 2), pygame.SRCALPHA)
    pygame.draw.rect(layer, (0, 0, 0, alpha),
                     pygame.Rect(spread, spread, rect.width, rect.height), border_radius=radius)
    surface.blit(layer, (rect.x - spread, rect.y - spread))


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
        text.draw(surface, self.label, self.rect.center, size=self.size,
                  color=label_color, bold=True, anchor="center")


class TextField:
    """A single line input that only accepts digits."""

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


def panel(surface, rect, fill=theme.PANEL, border=theme.LINE, radius=12):
    rounded(surface, rect, radius, fill, 1, border)


def progress(surface, rect, fraction, color, back=theme.FIELD):
    rounded(surface, rect, rect.height // 2, back)
    width = int(rect.width * max(0.0, min(1.0, fraction)))
    if width > 2:
        rounded(surface, pygame.Rect(rect.x, rect.y, width, rect.height), rect.height // 2, color)


def vgradient(surface, rect, top_color, bottom_color, radius=0):
    """Fill a rectangle with a smooth top-to-bottom gradient."""
    layer = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for y in range(rect.height):
        factor = y / float(max(1, rect.height - 1))
        pygame.draw.line(layer, mix(top_color, bottom_color, factor), (0, y), (rect.width, y))
    if radius:
        mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
        layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(layer, rect.topleft)


def mix(first, second, factor):
    return tuple(int(a + (b - a) * factor) for a, b in zip(first, second))


def light_pool(surface, center, radius, color=(255, 214, 150), alpha=26):
    """A soft round glow, drawn as a few fading rings."""
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    steps = 7
    for step in range(steps, 0, -1):
        r = int(radius * step / float(steps))
        fade = int(alpha * (1 - step / float(steps + 1)))
        pygame.draw.circle(glow, color + (fade,), (radius, radius), r)
    surface.blit(glow, (center[0] - radius, center[1] - radius))


def vignette(surface, rect, strength=120):
    """Darken the edges of a rectangle so the middle reads as lit."""
    layer = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    edge = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    edge.fill((0, 0, 0, strength))
    inner = pygame.Rect(0, 0, rect.width, rect.height).inflate(-rect.width // 3, -rect.height // 3)
    pygame.draw.rect(edge, (0, 0, 0, 0), inner, border_radius=40)
    for step in range(12):
        fade = int(strength * (1 - step / 12.0) * 0.5)
        pygame.draw.rect(layer, (0, 0, 0, fade),
                         pygame.Rect(0, 0, rect.width, rect.height).inflate(-step * 14, -step * 14),
                         border_radius=30, width=10)
    surface.blit(layer, rect.topleft)
