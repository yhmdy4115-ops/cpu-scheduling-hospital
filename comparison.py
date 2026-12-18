import pygame

import scheduler as core
import theme
import ui
from text import T

LEFT = pygame.Rect(24, 92, 452, 620)
RIGHT = pygame.Rect(492, 92, 764, 620)
FOOTER = pygame.Rect(24, 724, 1232, 56)

CARD_TOP = 52
CARD_STEP = 84
CARD_H = 78

COLUMNS = (("P", 0), ("Arrival", 104), ("Burst", 204), ("Completion", 324),
           ("Turnaround", 474), ("Waiting", 624))

FAMILY = {
    "fcfs": (86, 178, 214),
    "sjf_np": (118, 200, 138),
    "sjf_p": (118, 200, 138),
    "prio_np": (232, 154, 46),
    "prio_p": (232, 154, 46),
    "rr": (152, 132, 214),
}


class ComparisonScreen:
    def __init__(self, app, room):
        self.app = app
        self.text = app.text
        self.room = room
        self.patients = list(room.processes)
        self.ran = room.schedule.key
        self.quantum = room.schedule.quantum or 2
        self.schedules = {}
        for spec in core.ALGORITHMS:
            quantum = self.quantum if spec.needs_quantum else None
            self.schedules[spec.key] = core.solve(spec.key, self.patients, quantum)
        self.selected = self.ran
        self.flat_priorities = not any(patient.priority for patient in self.patients)
        self.colors = dict(getattr(room, "colors", {}))
        self.cards = {}
        for index, spec in enumerate(core.ALGORITHMS):
            self.cards[spec.key] = pygame.Rect(LEFT.x + 16, LEFT.y + CARD_TOP + index * CARD_STEP,
                                               LEFT.width - 32, CARD_H)
        self.buttons = {
            "back": ui.Button((FOOTER.x + 16, FOOTER.y + 6, 200, 44), T("Back to the report"),
                              self.back, style="ghost", size=15),
            "menu": ui.Button((FOOTER.x + 232, FOOTER.y + 6, 168, 44), T("New shift"),
                              self.to_menu, style="primary", size=15),
        }

    def best_key(self):
        return min(self.schedules, key=lambda key: self.schedules[key].avg_waiting)

    def best_keys(self):
        lowest = self.schedules[self.best_key()].avg_waiting
        return {key for key, schedule in self.schedules.items()
                if abs(schedule.avg_waiting - lowest) < 1e-9}

    def select(self, key):
        if key in self.schedules:
            self.selected = key

    def step(self, delta):
        keys = [spec.key for spec in core.ALGORITHMS]
        self.selected = keys[(keys.index(self.selected) + delta) % len(keys)]

    def back(self):
        self.app.back_to_report()

    def to_menu(self):
        self.app.to_menu()

    def handle(self, event):
        for button in self.buttons.values():
            if button.handle(event):
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for spec in core.ALGORITHMS:
                if self.cards[spec.key].collidepoint(event.pos):
                    self.select(spec.key)
                    return
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.back()
        elif pygame.K_1 <= event.key <= pygame.K_6:
            self.select(core.ALGORITHMS[event.key - pygame.K_1].key)
        elif event.key in (pygame.K_UP, pygame.K_LEFT):
            self.step(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_RIGHT):
            self.step(1)

    def update(self, dt):
        pass

    def draw(self, surface):
        ui.vgradient(surface, surface.get_rect(), theme.BG_TOP, theme.BG_BOTTOM)
        self.draw_header(surface)
        self.draw_list(surface)
        self.draw_detail(surface)
        self.draw_footer(surface)

    def draw_header(self, surface):
        count = len(self.patients)
        self.text.draw(surface, T("CPU Scheduling GUI"), (40, 26), size=34, color=theme.TEXT, bold=True)
        self.text.draw(surface, (T("Comparison: the same %d patients through all six algorithms")
                                 if count != 1 else
                                 T("Comparison: the same %d patient through all six algorithms"))
                       % count,
                       (42, 68), size=15, color=theme.MUTED)
        self.text.draw(surface, T("Operating Systems project"), (theme.CANVAS_W - 40, 30), size=13,
                       color=theme.FAINT, anchor="topright")
        self.text.draw(surface, T("lowest average waiting is marked"),
                       (theme.CANVAS_W - 40, 50), size=13, color=theme.FAINT, anchor="topright")

    def pill(self, surface, x, y, label, color):
        width = self.text.width(label, 10, True) + 18
        rect = pygame.Rect(x, y, width, 18)
        ui.rounded(surface, rect, 9, theme.FIELD, 1, color)
        self.text.draw(surface, label, rect.center, size=10, color=color, bold=True, anchor="center")
        return rect.right + 8

    def draw_list(self, surface):
        ui.panel(surface, LEFT)
        x = LEFT.x + 20
        self.text.heading(surface, T("Average waiting"), (x, LEFT.y + 18), LEFT.width - 40, theme.FAINT)
        best = self.best_keys()

        for index, spec in enumerate(core.ALGORITHMS):
            rect = self.cards[spec.key]
            schedule = self.schedules[spec.key]
            chosen = self.selected == spec.key
            tint = FAMILY.get(spec.key, theme.AMBER)
            if chosen:
                ui.shadow(surface, rect, 10, 5, 100)
                ui.vgradient(surface, rect, theme.shade(tint, -108), theme.shade(tint, -132), radius=12)
                ui.rounded(surface, rect, 12, tint, 2)
            else:
                ui.vgradient(surface, rect, theme.CARD_TOP, theme.CARD_BOTTOM, radius=12)
                ui.rounded(surface, rect, 12, theme.LINE_SOFT, 1)
            ui.rect(surface, tint, pygame.Rect(rect.x, rect.y + 12, 4, rect.height - 24),
                             border_radius=2)

            badge = pygame.Rect(rect.x + 16, rect.y + 14, 24, 24)
            ui.circle(surface, tint if chosen else theme.shade(tint, -70), badge.center, 12)
            self.text.draw(surface, str(index + 1), badge.center, size=13,
                           color=theme.BADGE_ON if chosen else theme.BADGE_TEXT, bold=True, anchor="center")

            name_color = theme.CARD_TEXT if chosen else theme.TEXT
            sub_color = theme.CARD_SUBTEXT if chosen else theme.FAINT
            label = spec.short + ("  q=%d" % self.quantum if spec.needs_quantum else "")
            self.text.draw(surface, label, (rect.x + 48, rect.y + 10), size=15,
                           color=name_color, bold=True)
            self.text.draw(surface, T("avg turnaround %s") % self.app.number(schedule.avg_turnaround),
                           (rect.x + 48, rect.y + 31), size=11, color=sub_color)
            self.text.draw(surface, self.app.number(schedule.avg_waiting),
                           (rect.right - 16, rect.y + 2), size=22,
                           color=theme.CARD_TEXT if chosen else theme.GREEN, bold=True, mono=True,
                           anchor="topright")
            self.text.draw(surface, T("avg waiting"), (rect.right - 16, rect.y + 31), size=10,
                           color=sub_color, anchor="topright")

            px = rect.x + 48
            if spec.key == self.ran:
                px = self.pill(surface, px, rect.y + 52, T("you ran this"), theme.ACCENT)
            if spec.key in best:
                self.pill(surface, px, rect.y + 52, T("lowest waiting"), theme.GREEN)

        note = (T("Priorities are 0 for every patient, so both priority algorithms fall back "
                  "to arrival order.") if self.flat_priorities else
                T("Priority algorithms use the priority numbers from the shift you ran."))
        for index, line in enumerate(self.text.wrap(note, LEFT.width - 40, 11)[:2]):
            self.text.draw(surface, line, (x, LEFT.bottom - 46 + index * 16), size=11,
                           color=theme.ACCENT if self.flat_priorities else theme.FAINT)

    def draw_detail(self, surface):
        ui.panel(surface, RIGHT)
        x = RIGHT.x + 20
        spec = core.algorithm(self.selected)
        schedule = self.schedules[self.selected]

        self.text.heading(surface, T("Patient table"), (x, RIGHT.y + 18), RIGHT.width - 40, theme.FAINT)
        self.text.draw(surface, spec.short, (x, RIGHT.y + 40), size=22, color=theme.TEXT, bold=True)
        source = (T("this is the shift you just ran") if self.selected == self.ran
                  else T("you did not run this one, so it is computed here"))
        self.text.draw(surface, T("same patients, %s") % source, (x, RIGHT.y + 68), size=11,
                       color=theme.FAINT)

        self.stat(surface, pygame.Rect(RIGHT.right - 268, RIGHT.y + 34, 118, 48),
                  T("avg turnaround"), self.app.number(schedule.avg_turnaround))
        self.stat(surface, pygame.Rect(RIGHT.right - 140, RIGHT.y + 34, 118, 48),
                  T("avg waiting"), self.app.number(schedule.avg_waiting))

        header_y = RIGHT.y + 100
        for label, offset in COLUMNS:
            anchor = "topright" if offset else "topleft"
            position = (x + offset + (46 if offset else 0), header_y)
            self.text.draw(surface, T(label), position, size=11, color=theme.FAINT, bold=True,
                           anchor=anchor)
        ui.line(surface, theme.LINE_SOFT, (x, header_y + 18), (RIGHT.right - 20, header_y + 18))

        rows = schedule.rows()
        step = 22 if len(rows) <= 16 else 18
        y = header_y + 26
        for index, row in enumerate(rows):
            if index % 2 == 1:
                ui.rect(surface, theme.PANEL_LIGHT,
                                 pygame.Rect(x - 6, y - 4, RIGHT.width - 28, step), border_radius=4)
            color = self.colors.get(row["pid"], theme.patient_color(index))
            ui.rect(surface, color, pygame.Rect(x, y + 3, 5, 10), border_radius=2)
            self.text.draw(surface, row["pid"], (x + 12, y), size=12, color=theme.TEXT, mono=True)
            for key, offset in (("arrival", 104), ("burst", 204), ("completion", 324),
                                ("turnaround", 474), ("waiting", 624)):
                self.text.draw(surface, str(row[key]), (x + offset + 46, y), size=12,
                               color=theme.TEXT, mono=True, anchor="topright")
            y += step

        y += 6
        ui.line(surface, theme.LINE, (x, y), (RIGHT.right - 20, y))
        y += 10
        self.text.draw(surface, T("Average"), (x + 12, y), size=13, color=theme.MUTED)
        self.text.draw(surface, self.app.number(schedule.avg_turnaround), (x + 474 + 46, y),
                       size=13, color=theme.GREEN, mono=True, bold=True, anchor="topright")
        self.text.draw(surface, self.app.number(schedule.avg_waiting), (x + 624 + 46, y),
                       size=13, color=theme.GREEN, mono=True, bold=True, anchor="topright")

        strip = pygame.Rect(x, y + 34, RIGHT.width - 40, 30)
        ui.rect(surface, theme.FIELD, strip, border_radius=5)
        total = max(1, schedule.makespan)
        scale = strip.width / float(total)
        for segment in schedule.segments:
            x0 = strip.x + segment.start * scale
            x1 = strip.x + segment.end * scale
            rect = pygame.Rect(int(x0), strip.y + 3, max(2, int(x1 - x0) - 1), strip.height - 6)
            ui.rounded(surface, rect, 3,
                       self.colors.get(segment.pid, theme.patient_color(self.pid_index(segment.pid))))

        stats = T("CPU busy %d%%   ·   total time %d   ·   idle %d   ·   switches %d") % (
            round(schedule.utilisation * 100), schedule.makespan, schedule.idle_time,
            schedule.context_switches)
        self.text.draw(surface, stats, (x, strip.bottom + 12), size=12, color=theme.MUTED)
        self.text.draw(surface, T("waiting = turnaround - burst   ·   turnaround = completion - arrival"),
                       (x, strip.bottom + 32), size=11, color=theme.FAINT)

        lines = self.text.wrap(self.app.algorithm_note(spec.key), RIGHT.width - 68, 12)[:3]
        height = 42 + 16 * len(lines)
        if RIGHT.bottom - 16 - (strip.bottom + 56) > height:
            box = pygame.Rect(x, strip.bottom + 56, RIGHT.width - 40, height)
            ui.rounded(surface, box, 10, theme.PANEL_LIGHT, 1, theme.LINE_SOFT)
            self.text.draw(surface, T("HOW THIS ONE CHOOSES"), (box.x + 14, box.y + 12), size=10,
                           color=theme.AMBER, bold=True)
            for index, line in enumerate(lines):
                self.text.draw(surface, line, (box.x + 14, box.y + 30 + index * 16), size=12,
                               color=theme.MUTED)

    def stat(self, surface, rect, label, value):
        ui.rounded(surface, rect, 8, theme.FIELD, 1, theme.LINE_SOFT)
        self.text.draw(surface, label, (rect.x + 12, rect.y + 8), size=10, color=theme.FAINT, bold=True)
        self.text.draw(surface, value, (rect.x + 12, rect.y + 22), size=18, color=theme.GREEN,
                       bold=True, mono=True)

    def pid_index(self, pid):
        for index, patient in enumerate(self.patients):
            if patient.pid == pid:
                return index
        return 0

    def draw_footer(self, surface):
        ui.panel(surface, FOOTER, fill=theme.PANEL)
        for button in self.buttons.values():
            button.draw(surface, self.text)
        self.text.draw(surface, T("click a row or press 1-6 to switch   ·   Esc goes back to the report"),
                       (FOOTER.right - 16, FOOTER.y + 16), size=12, color=theme.FAINT, anchor="topright")
