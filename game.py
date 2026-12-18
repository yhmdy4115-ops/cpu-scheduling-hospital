import pygame

import theme
import ui
from comparison import ComparisonScreen
from er import EmergencyRoom
from setup_screen import SetupScreen


class App:
    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("CPU Scheduling GUI - Emergency Department")
        info = pygame.display.Info()
        scale = min(1.0, (info.current_w - 40) / float(theme.CANVAS_W),
                    (info.current_h - 80) / float(theme.CANVAS_H))
        self.window = pygame.display.set_mode((int(theme.CANVAS_W * scale),
                                               int(theme.CANVAS_H * scale)),
                                              pygame.RESIZABLE)
        self.canvas = pygame.Surface((theme.CANVAS_W, theme.CANVAS_H))
        self.timer = pygame.time.Clock()
        self.fonts = ui.Fonts()
        self.text = ui.Text(self.fonts)
        self.running = True
        self.overlay_buttons = {
            "replay": ui.Button((0, 0, 0, 0), "Run it again", self.replay, style="primary"),
            "menu": ui.Button((0, 0, 0, 0), "New shift", self.to_menu, style="ghost"),
            "close": ui.Button((0, 0, 0, 0), "Close", self.close_results, style="quiet"),
            "compare": ui.Button((0, 0, 0, 0), "Compare all six", self.open_comparison,
                                 style="ghost"),
        }
        self.setup = SetupScreen(self)
        self.screen = self.setup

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
        return notes[key]

    def _canvas_position(self, position):
        width, height = self.window.get_size()
        return (int(position[0] * theme.CANVAS_W / float(width)),
                int(position[1] * theme.CANVAS_H / float(height)))

    def run(self):
        while self.running:
            dt = min(self.timer.tick(60) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    continue
                if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                    event.pos = self._canvas_position(event.pos)
                self.screen.handle(event)

            self.screen.update(dt)
            self.canvas.fill(theme.BG)
            self.screen.draw(self.canvas)
            if self.window.get_size() != (theme.CANVAS_W, theme.CANVAS_H):
                pygame.transform.smoothscale(self.canvas, self.window.get_size(), self.window)
            else:
                self.window.blit(self.canvas, (0, 0))
            pygame.display.flip()

        pygame.quit()
