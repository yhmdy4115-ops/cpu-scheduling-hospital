import math

import pygame

import theme
import ui
from text import T

SCENE = pygame.Rect(24, 76, 872, 470)
SIDE = pygame.Rect(912, 76, 344, 636)
GANTT = pygame.Rect(24, 558, 872, 154)
FOOTER = pygame.Rect(24, 724, 1232, 56)

FLOOR_Y = 480
DOOR_X = 74
SERVED_X = 742
EXIT_X = 1010
QUEUE_START = 146
QUEUE_STEP = 78
QUEUE_SLOTS = 7

WALL_TOP = SCENE.top + 8
WALL_BOTTOM = 410


def patient(surface, x, feet_y, color, facing=1, bob=0.0, served=False, scale=1.0,
            walking=False, alpha=255, sitting=False):
    width, height = int(84 * scale), int(168 * scale)
    layer = pygame.Surface((width, height), pygame.SRCALPHA)
    cx = width // 2
    gown = theme.shade(color, 8)
    gown_dark = theme.shade(color, -40)
    skin = (231, 194, 160)
    hair = (52, 40, 34)

    if sitting:
        base = height - 26 - int(bob)
        pygame.draw.ellipse(layer, (0, 0, 0, 70), pygame.Rect(cx - 24, height - 12, 48, 10))
        pygame.draw.rect(layer, gown_dark, pygame.Rect(cx - 16, base - 22, 42, 16), border_radius=7)
        pygame.draw.rect(layer, gown_dark, pygame.Rect(cx + 14, base - 22, 14, 26), border_radius=6)
        body = pygame.Rect(cx - 18, base - 64, 38, 46)
        pygame.draw.rect(layer, gown, body, border_radius=13)
        pygame.draw.rect(layer, theme.shade(gown, 22), pygame.Rect(cx - 11, base - 52, 24, 24),
                         border_radius=8)
        head_y = base - 80
    else:
        base = height - 12 - int(bob)
        pygame.draw.ellipse(layer, (0, 0, 0, 80), pygame.Rect(cx - 23, height - 18, 46, 13))
        body = pygame.Rect(cx - 19, base - 58, 38, 56)
        pygame.draw.rect(layer, gown, body, border_radius=15)
        pygame.draw.rect(layer, theme.shade(gown, 22), pygame.Rect(cx - 13, base - 40, 26, 30),
                         border_radius=9)
        pygame.draw.ellipse(layer, gown_dark, pygame.Rect(cx - 15, base - 4, 14, 8))
        pygame.draw.ellipse(layer, gown_dark, pygame.Rect(cx + 1, base - 4, 14, 8))
        pygame.draw.rect(layer, skin, pygame.Rect(cx - 24, base - 50, 8, 30), border_radius=4)
        pygame.draw.rect(layer, skin, pygame.Rect(cx + 16, base - 50, 8, 30), border_radius=4)
        head_y = base - 74

    head = int(17 * scale)
    pygame.draw.circle(layer, skin, (cx, head_y), head)
    pygame.draw.arc(layer, hair, pygame.Rect(cx - head, head_y - head, head * 2, head * 2), 0.6, 2.6, 5)
    pygame.draw.circle(layer, (34, 28, 26), (cx - int(6 * scale), head_y - 1), max(1, int(2 * scale)))
    pygame.draw.circle(layer, (34, 28, 26), (cx + int(5 * scale), head_y - 1), max(1, int(2 * scale)))
    if walking:
        pygame.draw.arc(layer, gown_dark, pygame.Rect(cx - 7, head_y + 6, 14, 8), 3.4, 6.0, 2)
    pygame.draw.rect(layer, color, pygame.Rect(cx + 15, (base - 22) if not sitting else (base - 40),
                                               9, 5), border_radius=2)
    if served:
        pygame.draw.ellipse(layer, theme.AMBER, pygame.Rect(cx - 32, height - 24, 64, 18), 3)

    layer.set_alpha(alpha)
    ui.blit(surface, layer, (int(x) - cx, int(feet_y) - height + 12))


def doctor(surface, x, feet_y, busy, walking=False, facing=1):
    width, height = 96, 190
    layer = pygame.Surface((width, height), pygame.SRCALPHA)
    cx = width // 2
    base = height - 14
    coat = (238, 241, 244)
    coat_shade = (198, 206, 214)

    pygame.draw.ellipse(layer, (0, 0, 0, 80), pygame.Rect(cx - 25, height - 18, 50, 12))
    pygame.draw.rect(layer, (46, 56, 70), pygame.Rect(cx - 17, base - 30, 14, 28), border_radius=5)
    pygame.draw.rect(layer, (46, 56, 70), pygame.Rect(cx + 3, base - 30, 14, 28), border_radius=5)
    body = pygame.Rect(cx - 22, base - 106, 44, 82)
    pygame.draw.rect(layer, coat, body, border_radius=13)
    pygame.draw.polygon(layer, coat_shade, [(cx - 8, base - 104), (cx, base - 66), (cx + 8, base - 104)])
    pygame.draw.rect(layer, (74, 128, 190), pygame.Rect(cx - 7, base - 100, 14, 26), border_radius=4)

    head_y = base - 122
    pygame.draw.circle(layer, (222, 178, 142), (cx, head_y), 18)
    pygame.draw.arc(layer, (48, 38, 32), pygame.Rect(cx - 18, head_y - 18, 36, 36), 0.5, 2.7, 5)
    pygame.draw.circle(layer, (40, 32, 28), (cx - 6, head_y), 2)
    pygame.draw.circle(layer, (40, 32, 28), (cx + 6, head_y), 2)
    pygame.draw.arc(layer, (150, 104, 84), pygame.Rect(cx - 7, head_y + 5, 14, 9), 3.3, 6.0, 2)

    pygame.draw.arc(layer, (60, 70, 84), pygame.Rect(cx - 16, base - 96, 32, 40), 0.4, 2.7, 3)
    pygame.draw.circle(layer, (60, 70, 84), (cx + 13, base - 62), 4)

    arm = base - 96 + (int(4 * busy) if busy else 0)
    pygame.draw.line(layer, coat, (cx - 20, base - 92), (cx - 34, arm + 26), 9)
    pygame.draw.line(layer, coat, (cx + 20, base - 92), (cx + 34, arm + 18), 9)
    if busy:
        pygame.draw.rect(layer, (246, 246, 240), pygame.Rect(cx + 28, arm + 14, 16, 20), border_radius=3)
        pygame.draw.line(layer, (150, 160, 172), (cx + 31, arm + 20), (cx + 41, arm + 20), 2)

    ui.blit(surface, layer, (int(x) - cx, int(feet_y) - height + 14))


class EmergencyRoom:
    def __init__(self, app, schedule):
        self.app = app
        self.text = app.text
        self.schedule = schedule
        self.processes = schedule.processes
        self.colors = {p.pid: theme.patient_color(i) for i, p in enumerate(self.processes)}
        if any(p.priority for p in self.processes):
            self.colors = {p.pid: theme.TRIAGE.get(p.priority, theme.MUTED) for p in self.processes}
        self.order = {p.pid: i for i, p in enumerate(self.processes)}
        self.clock = 0.0
        self.speeds = [1.0, 2.0, 4.0]
        self.speed_index = 1
        self.playing = True
        self.finished = False
        self.reported = False
        self.finished_for = 0.0
        self.time = 0.0
        self.x = {p.pid: DOOR_X - 70 for p in self.processes}
        self.show_results = False
        self.focus_pid = None
        self.flash = 0.0
        self.last_completed = set()
        self.result_card = None
        self._build_buttons()

    @property
    def theme_rect(self):
        """Where the light/dark pill sits: the header, or the report card."""
        if self.show_results and self.result_card is not None:
            card = self.result_card
            return pygame.Rect(card.right - 32 - 104, card.y + 16, 104, 24)
        return pygame.Rect(980, 24, 104, 26)

    def _build_buttons(self):
        self.buttons = {
            "pause": ui.Button((FOOTER.x, FOOTER.y + 4, 132, 44), T("Pause"), self.toggle_pause,
                               style="ghost", size=15),
            "replay": ui.Button((FOOTER.x + 340, FOOTER.y + 4, 116, 44), T("Replay"), self.replay,
                                style="ghost", size=15),
            "menu": ui.Button((FOOTER.x + 468, FOOTER.y + 4, 116, 44), T("New shift"), self.to_menu,
                              style="ghost", size=15),
            "speed1": ui.Button((FOOTER.x + 152, FOOTER.y + 4, 54, 44), T("1x"),
                                lambda: self.set_speed(0), style="quiet", size=15),
            "speed2": ui.Button((FOOTER.x + 212, FOOTER.y + 4, 54, 44), T("2x"),
                                lambda: self.set_speed(1), style="quiet", size=15),
            "speed4": ui.Button((FOOTER.x + 272, FOOTER.y + 4, 54, 44), T("4x"),
                                lambda: self.set_speed(2), style="quiet", size=15),
            "results": ui.Button((FOOTER.x + 600, FOOTER.y + 4, 190, 44), T("Full report"),
                                 self.open_results, style="primary", size=15),
        }

    def toggle_pause(self):
        if self.finished:
            self.replay()
            return
        self.playing = not self.playing

    def set_speed(self, index):
        self.speed_index = index

    def replay(self):
        self.clock = 0.0
        self.playing = True
        self.finished = False
        self.reported = False
        self.finished_for = 0.0
        self.show_results = False
        self.last_completed = set()
        for pid in self.x:
            self.x[pid] = DOOR_X - 70

    def to_menu(self):
        self.app.to_menu()

    def open_results(self):
        self.show_results = True

    def open_comparison(self):
        self.app.open_comparison()

    def current_frame(self):
        if self.finished:
            return None
        index = int(min(self.clock, max(0, self.schedule.makespan - 0.0001)))
        return self.schedule.frame_at(index)

    def update(self, dt):
        self.time += dt
        if self.playing and not self.finished:
            self.clock += dt * self.speeds[self.speed_index]
            if self.clock >= self.schedule.makespan:
                self.clock = float(self.schedule.makespan)
                self.finished = True
                self.playing = False
        if self.finished:
            self.finished_for += dt
            if self.finished_for > 0.9 and not self.reported:
                self.show_results = True
                self.reported = True

        frame = self.current_frame()
        self.focus_pid = frame.running if frame else None
        for process in self.processes:
            target = self._target(process)
            step = min(1.0, dt * 6.5)
            self.x[process.pid] += (target - self.x[process.pid]) * step

        just_done = {pid for pid, done in self.schedule.completion.items()
                     if done <= self.clock and pid not in self.last_completed}
        if just_done:
            self.flash = 0.5
        self.last_completed |= just_done
        self.flash = max(0.0, self.flash - dt)

    def _target(self, process):
        pid = process.pid
        if self.clock < process.arrival:
            return DOOR_X - 70
        if self.clock >= self.schedule.completion[pid]:
            return EXIT_X
        frame = self.current_frame()
        if frame and frame.running == pid:
            return SERVED_X
        if frame and pid in frame.waiting:
            place = frame.waiting.index(pid)
            if place < QUEUE_SLOTS:
                return QUEUE_START + place * QUEUE_STEP
            return QUEUE_START + (QUEUE_SLOTS - 1) * QUEUE_STEP
        return DOOR_X - 70

    def handle(self, event):
        if self.show_results:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                    self.show_results = False
                elif event.key == pygame.K_r:
                    self.replay()
                elif event.key == pygame.K_c:
                    self.app.open_comparison()
            for button in self.app.overlay_buttons.values():
                if button.handle(event):
                    return
            return

        for button in self.buttons.values():
            if button.handle(event):
                return

        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_SPACE:
            self.toggle_pause()
        elif event.key == pygame.K_1:
            self.set_speed(0)
        elif event.key == pygame.K_2:
            self.set_speed(1)
        elif event.key == pygame.K_3:
            self.set_speed(2)
        elif event.key == pygame.K_r:
            self.replay()
        elif event.key == pygame.K_ESCAPE:
            self.to_menu()
        elif event.key == pygame.K_TAB and self.finished:
            self.open_results()
        elif event.key == pygame.K_c and self.finished:
            self.open_comparison()

    def draw(self, surface):
        ui.vgradient(surface, surface.get_rect(), theme.BG_TOP, theme.BG_BOTTOM)
        self.draw_header(surface)
        self.draw_scene(surface)
        self.draw_gantt(surface)
        self.draw_side(surface)
        self.draw_footer(surface)
        if self.show_results:
            self.draw_results(surface)

    def draw_header(self, surface):
        self.text.draw(surface, T("CPU Scheduling GUI"), (24, 22), size=22, color=theme.TEXT, bold=True)
        spec = self.schedule
        label = spec.algorithm if spec.quantum is None else "%s · q=%d" % (spec.algorithm, spec.quantum)
        badge = pygame.Rect(250, 22, 0, 32)
        width = self.text.width(label, 14, True) + 28
        badge.width = width
        ui.rounded(surface, badge, 8, theme.PANEL_LIGHT, 1, theme.LINE)
        self.text.draw(surface, label, badge.center, size=14, color=theme.ACCENT, bold=True, anchor="center")

        moment = int(min(self.clock, self.schedule.makespan))
        self.text.draw(surface, T("t = %d / %d") % (moment, self.schedule.makespan),
                       (theme.CANVAS_W - 24, 22), size=22, color=theme.TEXT, bold=True,
                       mono=True, anchor="topright")
        state = T("paused") if not self.playing and not self.finished else (
            T("shift complete") if self.finished else T("%gx speed") % self.speeds[self.speed_index])
        self.text.draw(surface, state, (theme.CANVAS_W - 24, 50), size=12, color=theme.MUTED,
                       anchor="topright")

    def draw_scene(self, surface):
        ui.panel(surface, SCENE, fill=theme.SCENE_BG)
        inner = SCENE.inflate(-4, -4)

        wall = pygame.Rect(inner.x, inner.y, inner.width, WALL_BOTTOM - inner.y)
        ui.vgradient(surface, wall, theme.WALL_TOP, theme.WALL_BOTTOM)
        for x in range(wall.x, wall.right, 104):
            ui.line(surface, theme.WALL_LINE, (x, wall.y), (x, WALL_BOTTOM), 2)
        ui.rect(surface, theme.WALL_TRIM, pygame.Rect(wall.x, wall.y, wall.width, 9))

        sign = pygame.Rect(wall.x + 26, wall.y + 26, 232, 48)
        ui.rounded(surface, sign, 8, (146, 32, 36))
        self.text.draw(surface, T("EMERGENCY"), sign.center, size=24, color=(255, 240, 232),
                       bold=True, anchor="center")
        self.text.draw(surface, T("waiting room"), (sign.x, sign.bottom + 8), size=11, color=theme.FAINT)

        clock = pygame.Rect(wall.x + 430, wall.y + 22, 62, 62)
        ui.circle(surface, theme.CLOCK_FACE, clock.center, 31)
        ui.circle(surface, theme.CLOCK_RING, clock.center, 31, 3)
        minute = int(min(self.clock, self.schedule.makespan)) / float(max(1, self.schedule.makespan))
        angle = math.radians(-90 + minute * 360)
        ui.line(surface, theme.AMBER, clock.center,
                         (clock.centerx + math.cos(angle) * 22, clock.centery + math.sin(angle) * 22), 3)
        ui.circle(surface, theme.AMBER, clock.center, 3)
        self.text.draw(surface, T("t=%d") % int(min(self.clock, self.schedule.makespan)),
                       (clock.centerx, clock.bottom + 6), size=11, color=theme.MUTED,
                       mono=True, anchor="midtop")

        legend_x = wall.right - 300
        self.text.draw(surface, T("TRIAGE"), (legend_x, wall.y + 24), size=10, color=theme.FAINT, bold=True)
        for row, (level, label) in enumerate(((1, T("critical")), (2, T("serious")), (3, T("stable")))):
            y = wall.y + 42 + row * 18
            ui.rect(surface, theme.TRIAGE[level], pygame.Rect(legend_x, y, 10, 10), border_radius=3)
            self.text.draw(surface, T("%d %s") % (level, label), (legend_x + 18, y - 2), size=11,
                           color=theme.MUTED)

        board = pygame.Rect(wall.x + 186, wall.y + 88, 340, 100)
        ui.shadow(surface, board, 8, 5, 90)
        ui.vgradient(surface, board, theme.BOARD_TOP, theme.BOARD_BOTTOM, radius=8)
        ui.rounded(surface, board, 8, theme.BOARD_LINE, 1)
        ui.rect(surface, theme.AMBER, pygame.Rect(board.x + 14, board.y + 14, 3, 46), border_radius=2)
        self.text.draw(surface, T("TODAY'S RULE"), (board.x + 26, board.y + 10), size=10,
                       color=theme.ACCENT, bold=True)
        self.text.draw(surface, self.schedule.algorithm, (board.x + 26, board.y + 27), size=18,
                       color=theme.TEXT, bold=True)
        self.text.draw(surface, T("waiting time = minutes in the waiting room"),
                       (board.x + 26, board.y + 62), size=11, color=theme.MUTED)
        self.text.draw(surface, T("turnaround = arrival to discharge"),
                       (board.x + 26, board.y + 78), size=11, color=theme.MUTED)

        door = pygame.Rect(inner.x + 4, WALL_BOTTOM - 172, 92, 172)
        ui.rect(surface, theme.DOOR_FILL, door,
                         border_top_left_radius=10, border_top_right_radius=10)
        ui.rect(surface, theme.DOOR_LINE, door, 2,
                         border_top_left_radius=10, border_top_right_radius=10)
        self.text.draw(surface, T("ENTRANCE"), (door.centerx, door.bottom + 8), size=10,
                       color=theme.FAINT, anchor="midtop")

        floor = pygame.Rect(inner.x, WALL_BOTTOM, inner.width, inner.bottom - WALL_BOTTOM)
        ui.vgradient(surface, floor, theme.FLOOR_TOP, theme.FLOOR_BOTTOM)
        for y in range(WALL_BOTTOM + 24, floor.bottom, 24):
            ui.line(surface, theme.FLOOR_LINE, (inner.x, y), (inner.right, y), 2)
        ui.line(surface, theme.FLOOR_EDGE, (inner.x, WALL_BOTTOM), (inner.right, WALL_BOTTOM), 3)

        for slot in range(QUEUE_SLOTS):
            cx = QUEUE_START + slot * QUEUE_STEP
            back = pygame.Rect(cx - 30, FLOOR_Y - 96, 60, 38)
            seat = pygame.Rect(cx - 30, FLOOR_Y - 60, 60, 14)
            ui.rounded(surface, back, 5, theme.CHAIR_BACK)
            ui.rounded(surface, seat, 4, theme.CHAIR_SEAT)
            ui.rect(surface, theme.CHAIR_LEG, pygame.Rect(cx - 26, FLOOR_Y - 46, 8, 30), border_radius=3)
            ui.rect(surface, theme.CHAIR_LEG, pygame.Rect(cx + 18, FLOOR_Y - 46, 8, 30), border_radius=3)

        bed = pygame.Rect(SERVED_X - 62, FLOOR_Y - 62, 168, 20)
        ui.rect(surface, theme.BED_FRAME, pygame.Rect(bed.x, bed.y + 18, bed.width, 8), border_radius=4)
        ui.rect(surface, (222, 228, 234), bed, border_radius=8)
        ui.rect(surface, (200, 208, 216), pygame.Rect(bed.x + 6, bed.y - 12, 40, 16), border_radius=6)
        for leg_x in (bed.x + 14, bed.right - 22):
            ui.rect(surface, theme.BED_LEG, pygame.Rect(leg_x, bed.bottom + 4, 8, 34), border_radius=3)
            ui.circle(surface, theme.BED_WHEEL, (leg_x + 4, bed.bottom + 40), 6)
        ui.rect(surface, (60, 110, 150), pygame.Rect(bed.x + 96, bed.y + 2, 66, 16), border_radius=5)

        screen = pygame.Rect(bed.x + 12, 232, 92, 56)
        ui.line(surface, theme.STAND, (screen.centerx, screen.bottom), (screen.centerx, bed.y - 8), 4)
        ui.rounded(surface, screen, 6, theme.MONITOR)
        ui.rounded(surface, screen, 6, theme.MONITOR_LINE, 2)
        points = []
        for step in range(30):
            px = screen.x + 7 + step * 2.6
            phase = (step + int(self.time * 22)) % 11
            height = 0 if phase not in (5, 6) else (-15 if phase == 5 else 7)
            points.append((px, screen.centery + 6 + height))
        ui.lines(surface, (86, 220, 140), False, points, 2)
        self.text.draw(surface, T("HR 78"), (screen.x + 7, screen.y + 4), size=10, color=(120, 200, 160))

        ui.light_pool(surface, (bed.centerx + 10, bed.y - 40), 190, (255, 226, 178), 30)
        ui.polygon(surface, theme.LAMP,
                            [(bed.centerx - 34, inner.y + 10), (bed.centerx + 34, inner.y + 10),
                             (bed.centerx + 62, inner.y + 34), (bed.centerx - 62, inner.y + 34)])
        ui.ellipse(surface, (255, 244, 214),
                            pygame.Rect(bed.centerx - 40, inner.y + 30, 80, 14))
        ui.light_pool(surface, (bed.centerx, inner.y + 40), 150, (255, 236, 196), 22)

        doctor(surface, bed.x - 52, FLOOR_Y - 4, self.focus_pid is not None)

        ui.vignette(surface, inner, theme.VIGNETTE)

        frame = self.current_frame()
        waiting = list(frame.waiting) if frame else []
        served = frame.running if frame else None

        if len(waiting) > QUEUE_SLOTS:
            extra = len(waiting) - QUEUE_SLOTS
            label = T("+%d more waiting") % extra
            width = self.text.width(label, 11) + 20
            chip = pygame.Rect(0, 0, width, 22)
            chip.midbottom = (QUEUE_START + (QUEUE_SLOTS - 1) * QUEUE_STEP, FLOOR_Y - 150)
            ui.rounded(surface, chip, 6, theme.CHIP, 1, theme.LINE)
            self.text.draw(surface, label, chip.center, size=11, color=theme.MUTED, anchor="center")

        people = []
        for process in self.processes:
            x = self.x[process.pid]
            if x < DOOR_X - 22:
                continue
            state = "done" if self.clock >= self.schedule.completion[process.pid] else (
                "served" if process.pid == served else "queue")
            if state == "queue" and process.pid in waiting and waiting.index(process.pid) >= QUEUE_SLOTS:
                continue
            people.append((x, process, state))
        people.sort(key=lambda item: item[0])

        for x, process, state in people:
            color = self.colors[process.pid]
            walking = abs(self._target(process) - x) > 4
            bob = abs(math.sin(self.time * 8 + self.order[process.pid])) * 3 if walking else 0
            alpha = 255
            if state == "done":
                alpha = max(0, min(255, int(255 * (EXIT_X + 30 - x) / 70.0)))
            if state == "served" and abs(x - SERVED_X) < 8:
                self._on_bed(surface, bed, process, color)
            else:
                patient(surface, int(x), FLOOR_Y, color, facing=1, bob=bob,
                        served=(state == "served"), walking=walking, alpha=alpha,
                        sitting=(state == "queue" and not walking))
            self._draw_bubble(surface, x, process, state)

    def _on_bed(self, surface, bed, process, color):
        pillow = pygame.Rect(bed.x + 8, bed.y - 22, 46, 22)
        ui.rounded(surface, pillow, 7, (240, 244, 246))
        blanket = pygame.Rect(bed.x + 54, bed.y - 22, 108, 24)
        ui.rounded(surface, blanket, 9, (62, 112, 152))
        ui.line(surface, (46, 88, 122), (blanket.x + 6, blanket.y + 6),
                         (blanket.right - 6, blanket.y + 6), 2)
        ui.circle(surface, (231, 194, 160), (bed.x + 30, bed.y - 26), 16)
        ui.arc(surface, (52, 40, 34), pygame.Rect(bed.x + 14, bed.y - 42, 32, 32), 0.5, 2.7, 5)
        ui.rect(surface, color, pygame.Rect(bed.x + 52, bed.y - 18, 12, 6), border_radius=2)

    def _draw_bubble(self, surface, x, process, state):
        if state == "done":
            return
        color = self.colors[process.pid]
        label = process.pid
        width = self.text.width(label, 12, True, True) + 22
        bubble = pygame.Rect(0, 0, width + 12, 26)
        bubble.midbottom = (int(x), FLOOR_Y - 108)
        if state == "served":
            ui.light_pool(surface, bubble.center, 46, (255, 208, 120), 34)
        ui.shadow(surface, bubble, 6, 4, 90)
        ui.rounded(surface, bubble, 13, (247, 250, 252), 2, color)
        ui.circle(surface, color, (bubble.x + 13, bubble.centery), 5)
        self.text.draw(surface, label, (bubble.x + 22, bubble.y + 5), size=12,
                       color=theme.shade(color, -70), bold=True, mono=True)
        if state == "served":
            total = process.burst
            left = self.schedule.remaining_at(
                int(min(self.clock, self.schedule.makespan - 0.0001)), process.pid)
            bar = pygame.Rect(0, 0, 62, 8)
            bar.midtop = (int(x), bubble.top - 16)
            ui.progress(surface, bar, left / float(total) if total else 0, theme.AMBER)
            self.text.draw(surface, T("%d min left") % left, (bar.centerx, bar.top - 4), size=10,
                           color=theme.AMBER, anchor="midbottom")

    def draw_gantt(self, surface):
        ui.panel(surface, GANTT)
        self.text.draw(surface, T("TREATMENT TIMELINE"), (GANTT.x + 16, GANTT.y + 12), size=11,
                       color=theme.FAINT, bold=True)
        self.text.draw(surface, T("one block per turn in the treatment room"), (GANTT.right - 16, GANTT.y + 13),
                       size=11, color=theme.FAINT, anchor="topright")

        track = pygame.Rect(GANTT.x + 16, GANTT.y + 40, GANTT.width - 32, 52)
        ui.rect(surface, theme.FIELD, track, border_radius=6)
        total = max(1, self.schedule.makespan)
        scale = track.width / float(total)

        for segment in self.schedule.segments:
            if segment.start >= self.clock:
                continue
            end = min(segment.end, self.clock)
            x0 = track.x + segment.start * scale
            x1 = track.x + end * scale
            rect = pygame.Rect(int(x0), track.y + 4, max(2, int(x1 - x0) - 1), track.height - 8)
            color = self.colors.get(segment.pid, theme.AMBER)
            ui.rounded(surface, rect, 4, color)
            if rect.width > 24:
                self.text.draw(surface, segment.pid, rect.center, size=11, color=theme.BG,
                               bold=True, mono=True, anchor="center")

        playhead = track.x + int(min(self.clock, total) * scale)
        ui.line(surface, theme.AMBER, (playhead, track.y - 6), (playhead, track.bottom + 6), 2)

        step = 1
        while total / step > 12:
            step *= 2
        for moment in range(0, total + 1, step):
            x = track.x + moment * scale
            ui.line(surface, theme.LINE_SOFT, (x, track.bottom), (x, track.bottom + 5))
            self.text.draw(surface, str(moment), (x, track.bottom + 8), size=10, color=theme.FAINT,
                           mono=True, anchor="midtop")
        end_x = track.x + total * scale
        self.text.draw(surface, str(total), (end_x, track.bottom + 8), size=10, color=theme.MUTED,
                       mono=True, anchor="midtop")

        self.text.draw(surface, T("idle %d · busy %d · switches %d") %
                       (self.schedule.idle_time, self.schedule.busy_time,
                        self.schedule.context_switches),
                       (GANTT.x + 16, GANTT.bottom - 26), size=11, color=theme.FAINT)

    def draw_side(self, surface):
        ui.panel(surface, SIDE)
        x = SIDE.x + 16

        self.text.draw(surface, T("IN TREATMENT"), (x, SIDE.y + 14), size=11, color=theme.AMBER, bold=True)
        ui.line(surface, theme.LINE_SOFT, (x, SIDE.y + 32), (SIDE.right - 16, SIDE.y + 32))
        frame = self.current_frame()
        served = frame.running if frame else None
        if served:
            process = [p for p in self.processes if p.pid == served][0]
            color = self.colors[served]
            chip = pygame.Rect(x, SIDE.y + 34, 56, 30)
            ui.rounded(surface, chip, 8, color)
            self.text.draw(surface, served, chip.center, size=14, color=theme.BG, bold=True,
                           mono=True, anchor="center")
            left = self.schedule.remaining_at(int(min(self.clock, self.schedule.makespan - 0.0001)), served)
            self.text.draw(surface, T("%d of %d min left") % (left, process.burst), (x + 68, SIDE.y + 36),
                           size=13, color=theme.TEXT)
            self.text.draw(surface, T("arrived t=%d") % process.arrival, (x + 68, SIDE.y + 52),
                           size=11, color=theme.MUTED)
            bar = pygame.Rect(x, SIDE.y + 70, SIDE.width - 32, 8)
            ui.progress(surface, bar, left / float(process.burst) if process.burst else 0, color)
        else:
            self.text.draw(surface, T("the treatment room is empty"), (x, SIDE.y + 40), size=13, color=theme.FAINT)

        ui.line(surface, theme.LINE_SOFT, (x, SIDE.y + 96), (SIDE.right - 16, SIDE.y + 96))

        self.text.draw(surface, T("RESULTS"), (x, SIDE.y + 108), size=11, color=theme.FAINT, bold=True)
        self.text.draw(surface, T("as they finish"), (SIDE.right - 16, SIDE.y + 109), size=11,
                       color=theme.FAINT, anchor="topright")

        columns = [("P", 0), ("AT", 48), ("BT", 88), ("CT", 130), ("TAT", 180), ("WT", 236)]
        header_y = SIDE.y + 132
        for label, offset in columns:
            self.text.draw(surface, label, (x + offset, header_y), size=10, color=theme.FAINT,
                           bold=True, mono=True)
        ui.line(surface, theme.LINE_SOFT, (x, header_y + 16), (SIDE.right - 16, header_y + 16))

        rows = self.schedule.rows()
        step = 20 if len(rows) <= 16 else 17
        y = header_y + 22
        for index, row in enumerate(rows):
            if index % 2 == 1:
                ui.rect(surface, theme.PANEL_LIGHT, pygame.Rect(x - 4, y - 3, SIDE.width - 24, 19),
                                 border_radius=4)
            done = row["completion"] <= self.clock
            color = theme.TEXT if done else theme.FAINT
            self.text.draw(surface, row["pid"], (x + 2, y), size=11, color=color, mono=True)
            for key, offset in (("arrival", 48), ("burst", 88), ("completion", 130),
                                ("turnaround", 180), ("waiting", 236)):
                text = str(row[key]) if done or key in ("arrival", "burst") else "·"
                shade = color if key not in ("completion", "turnaround", "waiting") or done else theme.FAINT
                self.text.draw(surface, text, (x + offset, y), size=11, color=shade, mono=True)
            y += step

        line_y = y + 18
        frame = self.current_frame()
        waiting = list(frame.waiting) if frame else []
        room = (SIDE.bottom - 84) - line_y - 18
        capacity = room // 20
        shown = min(10, capacity - 1) if waiting and capacity >= 2 else 0
        if shown > 0:
            self.text.draw(surface, T("WAITING ROOM, NEXT FIRST"), (x, line_y), size=11,
                           color=theme.AMBER, bold=True)
            ui.line(surface, theme.LINE_SOFT, (x, line_y + 16), (SIDE.right - 16, line_y + 16))
            line_y += 18
            for place, pid in enumerate(waiting[:shown]):
                process = [p for p in self.processes if p.pid == pid][0]
                color = self.colors.get(pid, theme.MUTED)
                ui.rect(surface, color, pygame.Rect(x + 2, line_y + 3, 6, 12), border_radius=3)
                self.text.draw(surface, T("%d.") % (place + 1), (x + 14, line_y), size=11,
                               color=theme.FAINT, mono=True)
                self.text.draw(surface, pid, (x + 32, line_y), size=11, color=theme.TEXT, mono=True)
                self.text.draw(surface, T("burst %d") % process.burst, (x + 76, line_y), size=11,
                               color=theme.MUTED)
                line_y += 20
            if len(waiting) > shown:
                self.text.draw(surface, T("+%d more") % (len(waiting) - shown), (x + 14, line_y), size=11,
                               color=theme.FAINT)

        finished = [row for row in rows if row["completion"] <= self.clock]
        ui.line(surface, theme.LINE_SOFT, (x, SIDE.bottom - 76), (SIDE.right - 16, SIDE.bottom - 76))
        if finished:
            avg_wait = sum(r["waiting"] for r in finished) / float(len(finished))
            avg_turn = sum(r["turnaround"] for r in finished) / float(len(finished))
        else:
            avg_wait = avg_turn = 0.0
        self.text.draw(surface, T("average"), (x, SIDE.bottom - 62), size=11, color=theme.MUTED)
        self.text.draw(surface, self.app.number(avg_turn), (x + 180, SIDE.bottom - 62), size=12,
                       color=theme.GREEN, bold=True, mono=True)
        self.text.draw(surface, self.app.number(avg_wait), (x + 236, SIDE.bottom - 62), size=12,
                       color=theme.GREEN, bold=True, mono=True)
        self.text.draw(surface, T("%d of %d patients discharged") % (len(finished), len(rows)),
                       (x, SIDE.bottom - 40), size=11, color=theme.FAINT)

    def draw_footer(self, surface):
        ui.panel(surface, FOOTER, fill=theme.PANEL)
        self.buttons["results"].enabled = self.finished
        self.buttons["pause"].label = "Resume" if not self.playing and not self.finished else "Pause"
        for key in ("pause", "speed1", "speed2", "speed4", "replay", "menu"):
            self.buttons[key].draw(surface, self.text)
        for index, key in enumerate(("speed1", "speed2", "speed4")):
            if index == self.speed_index:
                rect = self.buttons[key].rect
                ui.rounded(surface, rect, 8, theme.AMBER)
                self.text.draw(surface, ["1x", "2x", "4x"][index], rect.center, size=15,
                               color=(38, 28, 8), bold=True, anchor="center")
        self.buttons["results"].draw(surface, self.text)
        self.text.draw(surface, T("Space pauses · 1 2 3 change speed · R replays · Esc goes back"),
                       (FOOTER.right - 16, FOOTER.y + 16), size=12, color=theme.FAINT, anchor="topright")

    def draw_results(self, surface):
        veil = ui.full_surface()
        veil.fill(theme.VEIL)
        surface.blit(veil, (0, 0))

        rows = self.schedule.rows()
        step = 22 if len(rows) <= 16 else 18
        height = 190 + len(rows) * step + 130
        card = pygame.Rect(0, 0, 720, min(height, 730))
        card.center = (theme.CANVAS_W // 2, theme.CANVAS_H // 2)
        self.result_card = card
        ui.shadow(surface, card, 16, 10, 140)
        ui.panel(surface, card, fill=theme.PANEL, border=theme.LINE, radius=16)

        ui.vgradient(surface, card, theme.RESULT_TOP, theme.RESULT_BOTTOM, radius=16)
        ui.rect(surface, theme.AMBER, pygame.Rect(card.x + 32, card.y + 26, 3, 16), border_radius=2)
        self.text.draw(surface, T("SHIFT COMPLETE"), (card.x + 42, card.y + 26), size=12,
                       color=theme.AMBER, bold=True)
        count = len(self.processes)
        self.text.draw(surface, (T("%d patient, %s") if count == 1 else T("%d patients, %s")) %
                       (count, self.schedule.algorithm),
                       (card.x + 32, card.y + 46), size=22, color=theme.TEXT, bold=True)
        if self.schedule.quantum:
            self.text.draw(surface, T("time quantum %d") % self.schedule.quantum,
                           (card.right - 32, card.y + 54), size=12, color=theme.MUTED, anchor="topright")

        columns = [("P", 0), (T("Arrival"), 70), (T("Burst"), 140), (T("Completion"), 210),
                   (T("Turnaround"), 330), (T("Waiting"), 460)]
        header_y = card.y + 96
        for label, offset in columns:
            self.text.draw(surface, label, (card.x + 32 + offset, header_y), size=11,
                           color=theme.FAINT, bold=True)
        ui.line(surface, theme.LINE_SOFT, (card.x + 32, header_y + 18),
                         (card.right - 32, header_y + 18))

        y = header_y + 26
        for index, row in enumerate(rows):
            if index % 2 == 1:
                ui.rect(surface, theme.PANEL_LIGHT,
                                 pygame.Rect(card.x + 24, y - 4, card.width - 48, step), border_radius=4)
            color = self.colors.get(row["pid"], theme.TEXT)
            ui.rect(surface, color, pygame.Rect(card.x + 32, y + 2, 5, 11), border_radius=2)
            self.text.draw(surface, row["pid"], (card.x + 44, y), size=12, color=theme.TEXT,
                           mono=True, bold=True)
            for key, offset in (("arrival", 70), ("burst", 140), ("completion", 210),
                                ("turnaround", 330), ("waiting", 460)):
                self.text.draw(surface, str(row[key]), (card.x + 32 + offset, y), size=12,
                               color=theme.TEXT, mono=True)
            y += step

        y += 4
        ui.line(surface, theme.LINE, (card.x + 32, y), (card.right - 32, y))
        y += 10
        self.text.draw(surface, T("Average"), (card.x + 44, y), size=13, color=theme.MUTED)
        self.text.draw(surface, self.app.number(self.schedule.avg_turnaround), (card.x + 32 + 330, y),
                       size=13, color=theme.GREEN, mono=True, bold=True)
        self.text.draw(surface, self.app.number(self.schedule.avg_waiting), (card.x + 32 + 460, y),
                       size=13, color=theme.GREEN, mono=True, bold=True)

        strip = pygame.Rect(card.x + 32, y + 34, card.width - 64, 34)
        ui.rect(surface, theme.FIELD, strip, border_radius=5)
        total = max(1, self.schedule.makespan)
        scale = strip.width / float(total)
        for segment in self.schedule.segments:
            x0 = strip.x + segment.start * scale
            x1 = strip.x + segment.end * scale
            rect = pygame.Rect(int(x0), strip.y + 3, max(2, int(x1 - x0) - 1), strip.height - 6)
            ui.rounded(surface, rect, 3, self.colors.get(segment.pid, theme.AMBER))

        stats = T("CPU busy %d%%   ·   total time %d   ·   idle %d   ·   switches %d") % (
            round(self.schedule.utilisation * 100), self.schedule.makespan,
            self.schedule.idle_time, self.schedule.context_switches)
        self.text.draw(surface, stats, (card.x + 32, strip.bottom + 16), size=12, color=theme.MUTED)

        self.app.overlay_buttons["replay"].rect = pygame.Rect(card.x + 32, card.bottom - 72, 150, 44)
        self.app.overlay_buttons["menu"].rect = pygame.Rect(card.x + 194, card.bottom - 72, 190, 44)
        self.app.overlay_buttons["compare"].rect = pygame.Rect(card.x + 396, card.bottom - 72,
                                                              160, 44)
        self.app.overlay_buttons["close"].rect = pygame.Rect(card.right - 150, card.bottom - 72, 118, 44)
        self.app.overlay_buttons["replay"].draw(surface, self.text)
        self.app.overlay_buttons["menu"].draw(surface, self.text)
        self.app.overlay_buttons["compare"].draw(surface, self.text)
        self.app.overlay_buttons["close"].draw(surface, self.text)
