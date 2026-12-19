import os
import sys

import pygame

import text
import theme
import ui
from text import T
from comparison import ComparisonScreen
from er import EmergencyRoom
from setup_screen import SetupScreen


def enable_dpi_awareness():
    """Ask Windows to stop stretching the window on a scaled display.

    A program that does not do this gets its window bitmap-stretched by
    Windows (125%, 150% and so on), and everything in it looks soft. Asking
    for real pixels keeps the window 1:1 with the screen. Linux and macOS do
    not scale this way, so there it does nothing.
    """
    if sys.platform != "win32":
        return
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    import ctypes

    try:  # Windows 10, version 1703 and newer
        if ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
            return
    except Exception:
        pass
    try:  # Windows 8.1 and newer
        if ctypes.windll.shcore.SetProcessDpiAwareness(2) == 0:
            return
    except Exception:
        pass
    try:  # Windows Vista and newer
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


MAX_SCALE = 2.5


def display_scale():
    """How much bigger than the 1280x800 layout this screen can show.

    The layout is drawn multiplied by this, so the window is as large as the
    screen allows and every letter is drawn at that size instead of being
    stretched. 1280x800 is the floor whenever the screen can hold it.
    """
    override = os.environ.get("HOSPITAL_SCALE")
    if override:
        try:
            return max(0.5, min(MAX_SCALE, float(override)))
        except ValueError:
            pass
    info = pygame.display.Info()
    desktop_w, desktop_h = info.current_w, info.current_h
    if desktop_w <= 0 or desktop_h <= 0:
        return 1.0
    usable_w = desktop_w - 16          # room for the window frame
    usable_h = desktop_h - 80          # room for the title bar and the taskbar
    fit = min(usable_w / float(theme.CANVAS_W), usable_h / float(theme.CANVAS_H))
    if usable_w >= theme.CANVAS_W and usable_h >= theme.CANVAS_H:
        fit = max(1.0, fit)
    return max(0.5, min(MAX_SCALE, fit))


class App:
    def __init__(self):
        enable_dpi_awareness()
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("CPU Scheduling GUI - Emergency Department")
        self.scale = display_scale()
        ui.set_scale(self.scale)
        self.fullscreen = False
        self.windowed_size = self._window_size()
        self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.canvas = pygame.Surface((ui.scaled(theme.CANVAS_W), ui.scaled(theme.CANVAS_H)))
        self.timer = pygame.time.Clock()
        self.fonts = ui.Fonts()
        self.arabic_font = bool(self.fonts.arabic())
        if not text.available():
            sys.stderr.write(text.NEEDS_PACKAGES + "\n")
        elif not self.arabic_font:
            sys.stderr.write(text.NEEDS_FONT + "\n")
        self.text = ui.Text(self.fonts)
        self.running = True
        self.overlay_buttons = {
            "replay": ui.Button((0, 0, 0, 0), "Run it again", self.replay, style="primary"),
            "menu": ui.Button((0, 0, 0, 0), "New shift", self.to_menu, style="ghost"),
            "close": ui.Button((0, 0, 0, 0), "Close", self.close_results, style="quiet"),
            "compare": ui.Button((0, 0, 0, 0), "Compare all six", self.open_comparison,
                                 style="ghost"),
        }
        self.theme_button = ui.Button((0, 0, 0, 0), "", self.toggle_theme, style="ghost")
        self.lang_button = ui.Button((0, 0, 0, 0), "", self.toggle_language, style="ghost")
        self.notice = None
        self.setup = SetupScreen(self)
        self.screen = self.setup

    def toggle_theme(self):
        theme.toggle()
        self.setup.names.clear()

    def toggle_language(self):
        """Switch between English and Arabic, or say why Arabic cannot start.

        Arabic needs two things this machine may not have: the shaping
        packages, and a font that really draws Arabic letters. If either is
        missing the app stays in English and shows one line saying which one,
        instead of switching to boxes or crashing in front of the room.
        """
        if text.rtl():
            text.apply("en")
            ui.set_rtl(False)
            self.notice = None
            return
        if not text.available():
            self.notice = (text.NEEDS_PACKAGES, pygame.time.get_ticks() + 12000)
            return
        if not self.arabic_font:
            self.notice = (text.NEEDS_FONT, pygame.time.get_ticks() + 12000)
            return
        try:
            text.toggle()
        except RuntimeError as error:
            self.notice = (str(error), pygame.time.get_ticks() + 12000)
            return
        ui.set_rtl(text.rtl())
        self.notice = None

    def _theme_rect(self):
        """Where the light/dark pill sits on the screen that is showing."""
        rect = getattr(self.screen, "theme_rect", None)
        if rect is None:
            # top right in English; in Arabic the title and the two small
            # lines take both corners, so the pills sit in the middle of the
            # header band, clear of both
            return pygame.Rect(1136 if not ui.RTL else 600, 66, 104, 24)
        return pygame.Rect(rect)

    def lang_label(self):
        """What the language pill says. Without the shaping packages, or
        without a font that draws Arabic, it says so in English instead of
        letting Arabic crash the app."""
        if text.rtl():
            return "English"
        if not text.available():
            return "Arabic needs 2 packages"
        if not self.arabic_font:
            return "Arabic needs a font"
        return "عربي"

    def _lang_rect(self):
        rect = self._theme_rect()
        width = max(104, self.text.width(self.lang_label(), 12) + 38)
        return pygame.Rect(rect.x - 8 - width, rect.y, width, rect.height)

    def draw_pills(self, surface):
        self.theme_button.rect = self._theme_rect()
        self.lang_button.rect = self._lang_rect()
        self._draw_pill(surface, self.theme_button.rect,
                        T("Light") if theme.MODE == "dark" else T("Dark"),
                        theme.AMBER if theme.MODE == "dark" else theme.AMBER_DEEP,
                        self.theme_button.hover)
        self._draw_pill(surface, self.lang_button.rect, self.lang_label(),
                        theme.ACCENT, self.lang_button.hover)
        self.draw_notice(surface)

    def _draw_pill(self, surface, rect, label, icon, hover=False):
        fill = theme.PANEL_LIGHT if hover else theme.PANEL
        ui.rounded(surface, rect, rect.height // 2, fill, 1, theme.LINE)
        ui.circle(surface, icon, (rect.x + 15, rect.centery), 6)
        self.text.draw(surface, label, (rect.x + 27, rect.centery), size=12,
                       color=theme.TEXT, anchor="midleft")

    def draw_notice(self, surface):
        if not self.notice:
            return
        message, until = self.notice
        if pygame.time.get_ticks() > until:
            self.notice = None
            return
        lines = message.split("\n")
        width = max(self.text.width(line, 13) for line in lines) + 40
        card = pygame.Rect(0, 0, width, 26 + 20 * len(lines))
        card.midbottom = (theme.CANVAS_W // 2, theme.CANVAS_H - 24)
        ui.shadow(surface, card, 10, 6, 120)
        ui.rounded(surface, card, 10, theme.PANEL, 1, theme.RED)
        for index, line in enumerate(lines):
            self.text.draw(surface, line, (card.x + 20, card.y + 13 + index * 20), size=13,
                           color=theme.TEXT)

    def to_menu(self):
        self.screen = self.setup

    def start_run(self, schedule):
        self.screen = EmergencyRoom(self, schedule)

    def replay(self):
        if isinstance(self.screen, EmergencyRoom):
            self.screen.replay()

    def close_results(self):
        if isinstance(self.screen, EmergencyRoom):
            self.screen.show_results = False

    def open_comparison(self):
        if isinstance(self.screen, EmergencyRoom):
            self.screen.show_results = False
            self.screen = ComparisonScreen(self, self.screen)

    def back_to_report(self):
        if isinstance(self.screen, ComparisonScreen):
            room = self.screen.room
            room.show_results = True
            self.screen = room

    def number(self, value):
        if isinstance(value, float):
            text = "%.2f" % value
            return text.rstrip("0").rstrip(".") if "." in text else text
        return str(value)

    def algorithm_note(self, key):
        notes = {
            "fcfs": "Whoever walked in first is served first.",
            "sjf_np": "The shortest treatment goes next, and it is not interrupted.",
            "sjf_p": "The shortest remaining treatment wins, so a quick patient can jump in.",
            "prio_np": "The lowest priority number goes next, with no interruptions.",
            "prio_p": "The lowest priority number wins, even mid treatment.",
            "rr": "One turn each, then back of the line.",
        }
        return T(notes[key])

    @staticmethod
    def _window_size():
        """The canvas at 1:1 when the display has room for it.

        The window is never bigger than the canvas, so the drawing is never
        stretched up and every pixel reaches the screen as drawn. On a screen
        too small for 1280x800 the window shrinks to fit and the canvas is
        scaled down once, which is the only case where anything is resampled.
        """
        return ui.scaled(theme.CANVAS_W), ui.scaled(theme.CANVAS_H)

    def fit(self):
        """How the canvas is placed in the window right now.

        The layout keeps its 16:10 proportions whatever the window is: the
        canvas is scaled by one factor for both axes and centred, with a
        margin at the sides when the window is a different shape. Filling the
        screen with F11 or maximising the window therefore never cuts anything
        off and never stretches the drawing out of shape.
        """
        window_w, window_h = self.window.get_size()
        canvas_w, canvas_h = self.canvas.get_size()
        if window_w <= 0 or window_h <= 0:
            return 1.0, (0.0, 0.0)
        factor = min(window_w / float(canvas_w), window_h / float(canvas_h))
        offset = ((window_w - canvas_w * factor) / 2.0,
                  (window_h - canvas_h * factor) / 2.0)
        return factor, offset

    def toggle_fullscreen(self):
        """F11: fill the screen, then F11 again to go back to the window."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.windowed_size = self.window.get_size()
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)

    def _resize(self, width, height):
        """The window was dragged or maximised: keep the layout, refit it."""
        if self.fullscreen or width <= 0 or height <= 0:
            return
        self.windowed_size = (width, height)
        self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)

    def _canvas_position(self, position):
        """Window pixels to layout units, so clicks land where they look."""
        factor, (offset_x, offset_y) = self.fit()
        return ((position[0] - offset_x) / factor / ui.SCALE,
                (position[1] - offset_y) / factor / ui.SCALE)

    def handle_event(self, event):
        """Send one event through the same path the window loop uses."""
        self.theme_button.rect = self._theme_rect()
        self.lang_button.rect = self._lang_rect()
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            event.pos = self._canvas_position(event.pos)
            event.pos = ui.mirror_point(event.pos)
        if event.type == pygame.VIDEORESIZE:
            self._resize(event.w, event.h)
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.toggle_fullscreen()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_t:
            self.toggle_theme()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_l:
            self.toggle_language()
            return
        if self.theme_button.handle(event) or self.lang_button.handle(event):
            return
        self.screen.handle(event)

    def run(self):
        while self.running:
            dt = min(self.timer.tick(60) / 1000.0, 0.05)
            for event in pygame.event.get():
                self.handle_event(event)

            self.screen.update(dt)
            self.canvas.fill(theme.BG)
            self.screen.draw(self.canvas)
            self.draw_pills(self.canvas)
            self.present()
            pygame.display.flip()

        pygame.quit()

    def present(self):
        """Put the canvas on the screen, fitted and centred in the window."""
        factor, (offset_x, offset_y) = self.fit()
        if factor == 1.0 and offset_x == 0 and offset_y == 0:
            self.window.blit(self.canvas, (0, 0))
            return
        width = max(1, int(round(self.canvas.get_width() * factor)))
        height = max(1, int(round(self.canvas.get_height() * factor)))
        self.window.fill((0, 0, 0))
        self.window.blit(pygame.transform.smoothscale(self.canvas, (width, height)),
                         (int(round(offset_x)), int(round(offset_y))))
