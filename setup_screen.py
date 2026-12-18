import os

import pygame

import scheduler as core
import team
import theme
import ui
from text import T

MAX_PROCESSES = 20
MAX_ARRIVAL = 9999
MAX_BURST = 999
# Triage is the three levels the legend and the README describe: 1 critical,
# 2 serious, 3 stable. Anything else is refused, so the ward never has to draw
# a patient with no triage colour.
MAX_PRIORITY = 3
FIELD_LIMITS = {"arrival": 4, "burst": 3, "priority": 1}
VISIBLE_ROWS = 9
ROW_H = 38

EXAMPLE = [
    (0, 5, 2),
    (1, 3, 3),
    (2, 8, 1),
    (3, 2, 1),
    (4, 4, 3),
]

TEAM_PANEL = pygame.Rect(32, 104, 300, 372)
LEGEND_PANEL = pygame.Rect(32, 492, 300, 252)
INPUT_PANEL = pygame.Rect(348, 104, 460, 640)
ALGO_PANEL = pygame.Rect(824, 104, 424, 640)

FIELDS = ("arrival", "burst", "priority")
HEADINGS = {"arrival": "Arrival", "burst": "Burst", "priority": "Priority"}
COLUMN_X = {"arrival": 56, "burst": 176, "priority": 296}
COLUMN_W = 108


class SetupScreen:
    def __init__(self, app):
        self.app = app
        self.text = app.text
        self.count = ui.TextField((0, 0, 96, 40), "5", limit=2, size=18)
        self.quantum = ui.TextField((0, 0, 96, 40), "2", limit=4, size=18)
        self.rows = []
        for _ in range(MAX_PROCESSES):
            self.rows.append({name: ui.TextField((0, 0, COLUMN_W, 34), "",
                                                 limit=FIELD_LIMITS[name])
                              for name in FIELDS})
        self.algorithm = "fcfs"
        self.scroll = 0
        self.scroll_track = None
        self.scroll_drag = False
        self.focus = None
        self.error = ""
        self.error_field = None
        self.cards = {}
        self.names = {}
        self.buttons = {
            "start": ui.Button((0, 0, 0, 0), T("Start shift"), self.start, size=18),
            "example": ui.Button((0, 0, 0, 0), T("Example"), self.load_example, style="ghost"),
            "clear": ui.Button((0, 0, 0, 0), T("Clear"), self.clear, style="quiet"),
        }
        self._layout()
        self.load_example(run_validation=False)

    def _layout(self):
        left = INPUT_PANEL.x + 24
        self.count.rect = pygame.Rect(left, INPUT_PANEL.y + 92, 96, 40)
        self._place_fields()
        self.quantum.rect = pygame.Rect(ALGO_PANEL.x + 24, ALGO_PANEL.y + 388, 96, 40)
        self.buttons["start"].rect = pygame.Rect(ALGO_PANEL.x + 24, ALGO_PANEL.y + 552,
                                                 ALGO_PANEL.width - 48, 56)
        self.buttons["example"].rect = pygame.Rect(left, INPUT_PANEL.bottom - 56, 116, 38)
        self.buttons["clear"].rect = pygame.Rect(left + 128, INPUT_PANEL.bottom - 56, 96, 38)
        for index, spec in enumerate(core.ALGORITHMS):
            column = index % 2
            row = index // 2
            rect = pygame.Rect(ALGO_PANEL.x + 24 + column * 194, ALGO_PANEL.y + 52 + row * 92, 182, 88)
            self.cards[spec.key] = rect

    def count_value(self):
        return int(self.count.value) if self.count.value.isdigit() else 0

    def visible_count(self):
        return max(0, min(MAX_PROCESSES, self.count_value()))

    def load_example(self, run_validation=True):
        self.count.set_value(str(len(EXAMPLE)))
        for index in range(MAX_PROCESSES):
            values = EXAMPLE[index] if index < len(EXAMPLE) else None
            for position, name in enumerate(FIELDS):
                self.rows[index][name].set_value(values[position] if values else "")
        self.scroll = 0
        if run_validation:
            self.error = ""
            self.error_field = None

    def clear(self):
        self.count.set_value("5")
        for row in self.rows:
            for name in FIELDS:
                row[name].set_value("")
        self.scroll = 0
        self.error = ""
        self.error_field = None
        self.focus = (0, "arrival")

    def choose(self, key):
        self.algorithm = key
        self.error = ""
        self.error_field = None

    def _active_fields(self):
        fields = [("count", None)]
        for index in range(self.visible_count()):
            for name in FIELDS:
                if name == "priority" and not core.algorithm(self.algorithm).needs_priority:
                    continue
                fields.append((index, name))
        if core.algorithm(self.algorithm).needs_quantum:
            fields.append(("quantum", None))
        return fields

    def _focus_next(self, step=1):
        fields = self._active_fields()
        if self.focus in fields:
            position = fields.index(self.focus)
        else:
            position = -step
        self.focus = fields[(position + step) % len(fields)]
        self._scroll_to_focus()

    def _scroll_to_focus(self):
        if not self.focus or self.focus[0] in ("count", "quantum"):
            return
        row = self.focus[0]
        if row < self.scroll:
            self.scroll = row
        elif row >= self.scroll + VISIBLE_ROWS:
            self.scroll = row - VISIBLE_ROWS + 1

    def update(self, dt):
        pass

    def _place_fields(self):
        left = INPUT_PANEL.x + 24
        top = INPUT_PANEL.y + 184
        for index, row in enumerate(self.rows):
            position = index - self.scroll
            inside = 0 <= position < VISIBLE_ROWS
            for name in FIELDS:
                if inside:
                    row[name].rect = pygame.Rect(left + COLUMN_X[name], top + position * ROW_H,
                                                 COLUMN_W, 30)
                else:
                    row[name].rect = pygame.Rect(-2000, -2000, COLUMN_W, 30)

    def _sync_focus(self):
        self.count.focused = self.focus == ("count", None)
        self.quantum.focused = self.focus == ("quantum", None)
        for index, row in enumerate(self.rows):
            for name in FIELDS:
                row[name].focused = self.focus == (index, name)

    def handle(self, event):
        self._place_fields()
        self._sync_focus()
        if event.type == pygame.MOUSEWHEEL:
            maximum = max(0, self.visible_count() - VISIBLE_ROWS)
            self.scroll = max(0, min(maximum, self.scroll - event.y))
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.scroll_track \
                and self.scroll_track.collidepoint(event.pos):
            self.scroll_drag = True
            self._scroll_to(event.pos[1])
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.scroll_drag = False
            return
        if event.type == pygame.MOUSEMOTION and self.scroll_drag:
            self._scroll_to(event.pos[1])
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.count.rect.collidepoint(event.pos):
                self.focus = ("count", None)
                return
            if core.algorithm(self.algorithm).needs_quantum and self.quantum.rect.collidepoint(event.pos):
                self.focus = ("quantum", None)
                return
            for index in range(self.visible_count()):
                if not (self.scroll <= index < self.scroll + VISIBLE_ROWS):
                    continue
                for name in FIELDS:
                    if name == "priority" and not core.algorithm(self.algorithm).needs_priority:
                        continue
                    if self.rows[index][name].rect.collidepoint(event.pos):
                        self.focus = (index, name)
                        return
            for key, rect in self.cards.items():
                if rect.collidepoint(event.pos):
                    self.choose(key)
                    return
            for button in self.buttons.values():
                if button.handle(event):
                    return
            self.focus = None
            return

        for button in self.buttons.values():
            if button.handle(event):
                return

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_TAB:
            self._focus_next(-1 if event.mod & pygame.KMOD_SHIFT else 1)
            return
        if event.key == pygame.K_RETURN:
            self.start()
            return
        if event.key == pygame.K_ESCAPE:
            self.focus = None
            return

        if self.focus is None:
            return
        if self.focus[0] == "count":
            if self.count.handle(event):
                self._count_changed()
        elif self.focus[0] == "quantum":
            self.quantum.handle(event)
        else:
            row, name = self.focus
            field = self.rows[row][name]
            field.limit = FIELD_LIMITS[name]
            if field.handle(event):
                self.error = ""
                self.error_field = None

    def _scroll_to(self, position):
        if not self.scroll_track:
            return
        maximum = max(0, self.visible_count() - VISIBLE_ROWS)
        if maximum == 0:
            self.scroll = 0
            return
        span = max(1, self.scroll_track.height - 1)
        fraction = (position - self.scroll_track.y) / float(span)
        self.scroll = max(0, min(maximum, int(round(fraction * maximum))))

    def _count_changed(self):
        if self.count.value == "":
            return
        count = self.visible_count()
        self.scroll = max(0, min(self.scroll, max(0, count - VISIBLE_ROWS)))
        self.error = ""
        self.error_field = None

    def start(self):
        try:
            processes = self._collect()
            quantum = self._read_quantum() if core.algorithm(self.algorithm).needs_quantum else None
            schedule = core.solve(self.algorithm, processes, quantum)
        except ValueError as error:
            self._fail(error)
            return
        self.error = ""
        self.error_field = None
        self.app.start_run(schedule)

    def _fail(self, error):
        self.error = str(error)
        field = getattr(error, "field", None)
        self.error_field = field
        if field:
            self.focus = field
            self._scroll_to_focus()

    def _read(self, row, name, label, lowest, highest):
        field = self.rows[row][name]
        text = field.value.strip()
        who = "P%d" % (row + 1)
        label = T(label)
        if text == "":
            raise FieldError(T("%s for %s is empty.") % (label, who), (row, name))
        if not text.isdigit():
            raise FieldError(T("%s for %s must be a whole number.") % (label, who), (row, name))
        value = int(text)
        if value < lowest:
            raise FieldError(T("%s for %s must be at least %d.") % (label, who, lowest), (row, name))
        if value > highest:
            raise FieldError(T("%s for %s is too large (the limit is %d).") % (label, who, highest),
                             (row, name))
        return value

    def _read_priority(self, row):
        """Triage is 1, 2 or 3 only, the three levels the legend shows."""
        field = self.rows[row]["priority"]
        text = field.value.strip()
        who = "P%d" % (row + 1)
        label = T("Priority")
        if text == "":
            raise FieldError(T("%s for %s is empty.") % (label, who), (row, "priority"))
        if not text.isdigit():
            raise FieldError(T("%s for %s must be a whole number.") % (label, who),
                             (row, "priority"))
        value = int(text)
        if value < 1 or value > MAX_PRIORITY:
            raise FieldError(T("%s for %s must be 1, 2 or 3.") % (label, who),
                             (row, "priority"))
        return value

    def _read_quantum(self):
        text = self.quantum.value.strip()
        if text == "":
            raise FieldError(T("The time quantum is empty."), ("quantum", None))
        value = int(text)
        if value < 1:
            raise FieldError(T("The time quantum must be at least 1."), ("quantum", None))
        if value > MAX_BURST:
            raise FieldError(T("The time quantum is too large (the limit is %d).") % MAX_BURST,
                             ("quantum", None))
        return value

    def _collect(self):
        count = self.count_value()
        if count < 1:
            raise FieldError(T("How many patients? Type a number from 1 to %d.") % MAX_PROCESSES,
                             ("count", None))
        if count > MAX_PROCESSES:
            raise FieldError(T("The department holds at most %d patients.") % MAX_PROCESSES,
                             ("count", None))
        spec = core.algorithm(self.algorithm)
        processes = []
        for index in range(count):
            arrival = self._read(index, "arrival", "Arrival time", 0, MAX_ARRIVAL)
            burst = self._read(index, "burst", "Burst time", 1, MAX_BURST)
            priority = 0
            if spec.needs_priority:
                priority = self._read_priority(index)
            processes.append(core.Process("P%d" % (index + 1), arrival, burst, priority, index))
        return processes

    def draw(self, surface):
        self._place_fields()
        ui.vgradient(surface, surface.get_rect(), theme.BG_TOP, theme.BG_BOTTOM)
        self.draw_header(surface)
        self.draw_team(surface)
        self.draw_legend(surface)
        self.draw_inputs(surface)
        self.draw_algorithms(surface)

    def draw_header(self, surface):
        self.text.draw(surface, T("CPU Scheduling GUI"), (40, 26), size=34, color=theme.TEXT, bold=True)
        self.text.draw(surface, T("Emergency Department: every patient is a process, every treatment is a burst"),
                       (42, 68), size=15, color=theme.MUTED)
        self.text.draw(surface, T("Operating Systems project"), (CANVAS_RIGHT, 30), size=13,
                       color=theme.FAINT, anchor="topright")
        self.text.draw(surface, T("six CPU scheduling algorithms"), (CANVAS_RIGHT, 50), size=13,
                       color=theme.FAINT, anchor="topright")

    def draw_team(self, surface):
        ui.panel(surface, TEAM_PANEL)
        self.text.heading(surface, T("Team"), (TEAM_PANEL.x + 20, TEAM_PANEL.y + 18),
                          TEAM_PANEL.width - 40, theme.FAINT)
        y = TEAM_PANEL.y + 52
        right = TEAM_PANEL.right - 18
        for index, (name, student_id) in enumerate(team.TEAM):
            image = self.name_image(index)
            if image is not None:
                ui.blit(surface, image, (right - image.get_width(), y))
            else:
                self.text.draw(surface, name, (right, y), size=15, color=theme.TEXT,
                               anchor="topright")
            label = student_id if student_id else "ID: ______"
            color = theme.MUTED if student_id else theme.FAINT
            self.text.draw(surface, label, (right, y + 26), size=12, color=color, mono=True,
                           anchor="topright")
            y += 52

    def name_image(self, index):
        key = (index, theme.MODE)
        if key in self.names:
            return self.names[key]
        path = os.path.join(HERE, "assets", "team", "member%d.png" % (index + 1))
        image = None
        if os.path.exists(path):
            try:
                image = pygame.image.load(path).convert_alpha()
            except pygame.error:
                image = None
        if image is not None and theme.MODE == "light":
            # the name images are white letters, so tint them for a light screen
            image.fill(theme.TEXT + (255,), special_flags=pygame.BLEND_RGBA_MULT)
        self.names[key] = image
        return image

    def draw_legend(self, surface):
        ui.panel(surface, LEGEND_PANEL)
        self.text.heading(surface, T("How it works"), (LEGEND_PANEL.x + 20, LEGEND_PANEL.y + 18),
                          LEGEND_PANEL.width - 40, theme.FAINT)
        lines = [
            (T("Arrival time"), T("when the patient walks in")),
            (T("Burst time"), T("how long the treatment takes")),
            (T("The algorithm"), T("decides who is treated next")),
        ]
        y = LEGEND_PANEL.y + 56
        for head, body in lines:
            self.text.draw(surface, head, (LEGEND_PANEL.x + 20, y), size=13, color=theme.ACCENT)
            self.text.draw(surface, body, (LEGEND_PANEL.x + 20, y + 18), size=12, color=theme.MUTED)
            y += 46
        self.text.draw(surface, T("Wait, turnaround and completion"), (LEGEND_PANEL.x + 20, LEGEND_PANEL.bottom - 56),
                       size=12, color=theme.FAINT)
        self.text.draw(surface, T("times are shown for every patient."), (LEGEND_PANEL.x + 20, LEGEND_PANEL.bottom - 40),
                       size=12, color=theme.FAINT)

    def draw_inputs(self, surface):
        ui.panel(surface, INPUT_PANEL)
        x = INPUT_PANEL.x + 24
        self.text.heading(surface, T("Patients"), (x, INPUT_PANEL.y + 18), INPUT_PANEL.width - 48)

        self.text.draw(surface, T("How many patients?"), (x, INPUT_PANEL.y + 60), size=14, color=theme.MUTED)
        self.text.draw(surface, T("type a number from 1 to %d") % MAX_PROCESSES,
                       (x + 156, INPUT_PANEL.y + 63), size=12, color=theme.FAINT)
        self.count.focused = self.focus == ("count", None)
        self.count.draw(surface, self.text, error=self.error_field == ("count", None))

        header_y = INPUT_PANEL.y + 154
        self.text.draw(surface, T("#"), (x, header_y), size=11, color=theme.FAINT, bold=True)
        for name in FIELDS:
            if name == "priority" and not core.algorithm(self.algorithm).needs_priority:
                continue
            rect = pygame.Rect(x + COLUMN_X[name], header_y - 2, COLUMN_W, 18)
            self.text.draw(surface, T(HEADINGS[name]).upper(), rect.center, size=11,
                           color=theme.FAINT, bold=True, anchor="center")

        top = INPUT_PANEL.y + 184
        for position in range(VISIBLE_ROWS):
            index = self.scroll + position
            if index >= self.visible_count():
                break
            y = top + position * ROW_H
            if index % 2 == 0:
                ui.rect(surface, theme.PANEL_LIGHT,
                                 pygame.Rect(x - 10, y - 5, INPUT_PANEL.width - 28, ROW_H - 4),
                                 border_radius=6)
            self.text.draw(surface, T("P%d") % (index + 1), (x + 4, y + 8), size=13,
                           color=theme.MUTED, mono=True)
            for name in FIELDS:
                if name == "priority" and not core.algorithm(self.algorithm).needs_priority:
                    continue
                field = self.rows[index][name]
                field.focused = self.focus == (index, name)
                field.draw(surface, self.text, error=self.error_field == (index, name))

        self.scroll_track = None
        if self.visible_count() > VISIBLE_ROWS:
            track = pygame.Rect(INPUT_PANEL.right - 18, top - 4, 4, VISIBLE_ROWS * ROW_H - 8)
            self.scroll_track = track.inflate(10, 0)
            ui.rect(surface, theme.LINE_SOFT, track, border_radius=2)
            span = VISIBLE_ROWS / float(self.visible_count())
            height = max(24, int(track.height * span))
            offset = int((track.height - height) * self.scroll / float(self.visible_count() - VISIBLE_ROWS))
            ui.rect(surface, theme.FAINT,
                             pygame.Rect(track.x, track.y + offset, track.width, height),
                             border_radius=2)

        if self.error:
            self.text.draw(surface, self.error, (x, INPUT_PANEL.bottom - 96), size=13, color=theme.RED)

        for button in (self.buttons["example"], self.buttons["clear"]):
            button.draw(surface, self.text)

    def draw_algorithms(self, surface):
        ui.panel(surface, ALGO_PANEL)
        x = ALGO_PANEL.x + 24
        self.text.heading(surface, T("Algorithm"), (x, ALGO_PANEL.y + 18), ALGO_PANEL.width - 48)

        families = {
            "fcfs": (86, 178, 214),
            "sjf_np": (118, 200, 138),
            "sjf_p": (118, 200, 138),
            "prio_np": (232, 154, 46),
            "prio_p": (232, 154, 46),
            "rr": (152, 132, 214),
        }
        for index, spec in enumerate(core.ALGORITHMS):
            rect = self.cards[spec.key]
            chosen = self.algorithm == spec.key
            tint = families.get(spec.key, theme.AMBER)
            if chosen:
                ui.shadow(surface, rect, 10, 6, 110)
                ui.vgradient(surface, rect, theme.shade(tint, -108), theme.shade(tint, -132), radius=12)
                ui.rounded(surface, rect, 12, tint, 2)
            else:
                ui.vgradient(surface, rect, theme.CARD_TOP, theme.CARD_BOTTOM, radius=12)
                ui.rounded(surface, rect, 12, theme.LINE_SOFT, 1)
            ui.rect(surface, tint, pygame.Rect(rect.x, rect.y + 12, 4, rect.height - 24),
                             border_radius=2)
            badge = pygame.Rect(rect.x + 16, rect.y + 16, 24, 24)
            ui.circle(surface, tint if chosen else theme.shade(tint, -70), badge.center, 12)
            self.text.draw(surface, str(index + 1), badge.center, size=13,
                           color=theme.BADGE_ON if chosen else theme.BADGE_TEXT, bold=True, anchor="center")
            title_color = theme.CARD_TEXT if chosen else theme.TEXT
            sub_color = theme.CARD_SUBTEXT if chosen else theme.FAINT
            lines = self.text.wrap(spec.short, rect.width - 62, 14, bold=True)[:2]
            top = rect.y + 26 - 9 * len(lines)
            for line_index, line in enumerate(lines):
                self.text.draw(surface, line, (rect.x + 48, top + line_index * 17),
                               size=14, color=title_color, bold=True)
            self.text.draw(surface, T(spec.kind.lower()), (rect.x + 48, rect.y + 48), size=12,
                           color=sub_color)
            hint = T("priority 1 = first") if spec.needs_priority else (
                T("time quantum") if spec.needs_quantum else T("no priority needed"))
            self.text.draw(surface, hint, (rect.x + 48, rect.y + 66), size=11, color=sub_color)
            if chosen:
                tick = pygame.Rect(rect.right - 28, rect.bottom - 28, 18, 18)
                ui.circle(surface, tint, tick.center, 9)
                ui.lines(surface, (14, 18, 22), False,
                                  [(tick.x + 4, tick.y + 9), (tick.x + 8, tick.y + 13),
                                   (tick.x + 14, tick.y + 5)], 2)

        if core.algorithm(self.algorithm).needs_quantum:
            self.text.draw(surface, T("Time quantum"), (x, ALGO_PANEL.y + 360), size=13, color=theme.MUTED)
            self.quantum.focused = self.focus == ("quantum", None)
            self.quantum.draw(surface, self.text, error=self.error_field == ("quantum", None))
            self.text.draw(surface, T("how long one turn at the counter lasts"),
                           (x + 112, ALGO_PANEL.y + 402), size=12, color=theme.FAINT)

        note = self.text.wrap(self.app.algorithm_note(self.algorithm), ALGO_PANEL.width - 48, 13)
        for note_index, line in enumerate(note[:3]):
            self.text.draw(surface, line, (x, ALGO_PANEL.y + 452 + note_index * 18), size=13,
                           color=theme.MUTED)

        self.buttons["start"].draw(surface, self.text)
        self.text.draw(surface, T("Enter starts, Tab moves between boxes"),
                       (ALGO_PANEL.x + ALGO_PANEL.width // 2, ALGO_PANEL.bottom - 22),
                       size=12, color=theme.FAINT, anchor="center")


class FieldError(ValueError):
    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


CANVAS_RIGHT = theme.CANVAS_W - 40
HERE = os.path.dirname(os.path.abspath(__file__))
