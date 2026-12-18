"""The six CPU scheduling algorithms.

Each one returns the schedule as a list of frames, one frame per time unit.
A frame says who is at the counter and who is waiting, in the order the rule
would serve them next. The Gantt blocks, the completion times and the waiting
times are all worked out from those frames, so the picture on screen and the
numbers in the table can never disagree.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0
    order: int = 0


@dataclass(frozen=True)
class Frame:
    time: int
    running: Optional[str]          # None means the counter stood empty
    waiting: Tuple[str, ...]        # customers in line, next one first


@dataclass(frozen=True)
class Segment:
    pid: str
    start: int
    end: int


@dataclass
class Schedule:
    key: str
    algorithm: str
    processes: List[Process]
    frames: List[Frame]
    quantum: Optional[int] = None
    segments: List[Segment] = field(default_factory=list)
    completion: Dict[str, int] = field(default_factory=dict)
    turnaround: Dict[str, int] = field(default_factory=dict)
    waiting: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.segments = _segments(self.frames)
        for frame in self.frames:
            if frame.running is not None:
                self.completion[frame.running] = frame.time + 1
        for process in self.processes:
            done = self.completion[process.pid]
            self.turnaround[process.pid] = done - process.arrival
            self.waiting[process.pid] = self.turnaround[process.pid] - process.burst

    # -- totals -------------------------------------------------------------
    @property
    def makespan(self) -> int:
        return len(self.frames)

    @property
    def busy_time(self) -> int:
        return sum(p.burst for p in self.processes)

    @property
    def idle_time(self) -> int:
        return self.makespan - self.busy_time

    @property
    def utilisation(self) -> float:
        return self.busy_time / self.makespan if self.makespan else 0.0

    @property
    def avg_waiting(self) -> float:
        return sum(self.waiting.values()) / len(self.processes)

    @property
    def avg_turnaround(self) -> float:
        return sum(self.turnaround.values()) / len(self.processes)

    @property
    def context_switches(self) -> int:
        switches = 0
        previous = None
        for segment in self.segments:
            if previous is not None and segment.pid != previous:
                switches += 1
            previous = segment.pid
        return switches

    @property
    def execution_order(self) -> List[str]:
        order: List[str] = []
        for segment in self.segments:
            if not order or order[-1] != segment.pid:
                order.append(segment.pid)
        return order

    def frame_at(self, moment: int) -> Optional[Frame]:
        if moment < 0 or moment >= len(self.frames):
            return None
        return self.frames[moment]

    def remaining_at(self, moment: int, pid: str) -> int:
        """How much of this process's burst is still to come from `moment` on."""
        return sum(1 for frame in self.frames[moment:] if frame.running == pid)

    def row(self, process: Process) -> dict:
        return {
            "pid": process.pid,
            "arrival": process.arrival,
            "burst": process.burst,
            "priority": process.priority,
            "completion": self.completion[process.pid],
            "turnaround": self.turnaround[process.pid],
            "waiting": self.waiting[process.pid],
        }

    def rows(self) -> List[dict]:
        return [self.row(p) for p in self.processes]


def _segments(frames: List[Frame]) -> List[Segment]:
    segments: List[Segment] = []
    for frame in frames:
        if frame.running is None:
            continue
        if segments and segments[-1].pid == frame.running and segments[-1].end == frame.time:
            last = segments[-1]
            segments[-1] = Segment(last.pid, last.start, frame.time + 1)
        else:
            segments.append(Segment(frame.running, frame.time, frame.time + 1))
    return segments


def _line(pending: List[Process], clock: int, rank: Callable[[Process], tuple],
          skip: Optional[Process] = None) -> Tuple[str, ...]:
    ready = [p for p in pending if p.arrival <= clock and p is not skip]
    return tuple(p.pid for p in sorted(ready, key=rank))


# ---------------------------------------------------------------------------
# Non-preemptive: the customer at the counter is served to the end.
# ---------------------------------------------------------------------------
def _non_preemptive(processes: List[Process], rank: Callable[[Process], tuple]) -> List[Frame]:
    pending = sorted(processes, key=lambda p: (p.arrival, p.order))
    frames: List[Frame] = []
    clock = 0
    while pending:
        if pending[0].arrival > clock:
            frames.append(Frame(clock, None, ()))
            clock += 1
            continue
        current = min([p for p in pending if p.arrival <= clock], key=rank)
        for _ in range(current.burst):
            frames.append(Frame(clock, current.pid, _line(pending, clock, rank, skip=current)))
            clock += 1
        pending.remove(current)
    return frames


def fcfs(processes: List[Process]) -> List[Frame]:
    return _non_preemptive(processes, lambda p: (p.arrival, p.order))


def sjf_non_preemptive(processes: List[Process]) -> List[Frame]:
    return _non_preemptive(processes, lambda p: (p.burst, p.arrival, p.order))


def priority_non_preemptive(processes: List[Process]) -> List[Frame]:
    return _non_preemptive(processes, lambda p: (p.priority, p.arrival, p.order))


# ---------------------------------------------------------------------------
# Preemptive: the kitchen looks at the line again at every time unit.
# ---------------------------------------------------------------------------
def _preemptive(processes: List[Process],
                rank: Callable[[Process, Dict[str, int]], tuple]) -> List[Frame]:
    remaining = {p.pid: p.burst for p in processes}
    frames: List[Frame] = []
    clock = 0
    while any(remaining[p.pid] > 0 for p in processes):
        active = [p for p in processes if remaining[p.pid] > 0]
        ready = [p for p in active if p.arrival <= clock]
        if not ready:
            frames.append(Frame(clock, None, ()))
            clock += 1
            continue
        current = min(ready, key=lambda p: rank(p, remaining))
        waiting = [p for p in active if p.arrival <= clock and p is not current]
        waiting.sort(key=lambda p: rank(p, remaining))
        frames.append(Frame(clock, current.pid, tuple(p.pid for p in waiting)))
        remaining[current.pid] -= 1
        clock += 1
    return frames


def sjf_preemptive(processes: List[Process]) -> List[Frame]:
    """Shortest remaining time first."""
    return _preemptive(processes, lambda p, remaining: (remaining[p.pid], p.arrival, p.order))


def priority_preemptive(processes: List[Process]) -> List[Frame]:
    return _preemptive(processes, lambda p, remaining: (p.priority, p.arrival, p.order))


# ---------------------------------------------------------------------------
# Round robin
# ---------------------------------------------------------------------------
def round_robin(processes: List[Process], quantum: int) -> List[Frame]:
    if quantum < 1:
        raise ValueError("the time quantum must be at least 1")

    remaining = {p.pid: p.burst for p in processes}
    upcoming = sorted(processes, key=lambda p: (p.arrival, p.order))
    queue: deque = deque()
    frames: List[Frame] = []
    clock = 0
    index = 0
    current: Optional[Process] = None
    left = 0

    while any(remaining[p.pid] > 0 for p in processes):
        while index < len(upcoming) and upcoming[index].arrival <= clock:
            queue.append(upcoming[index])
            index += 1

        if current is None or left == 0:
            if current is not None and remaining[current.pid] > 0:
                queue.append(current)
            if not queue:
                frames.append(Frame(clock, None, ()))
                clock += 1
                continue
            current = queue.popleft()
            left = quantum

        frames.append(Frame(clock, current.pid, tuple(p.pid for p in queue)))
        remaining[current.pid] -= 1
        left -= 1
        clock += 1
        if remaining[current.pid] == 0:
            current = None

    return frames


# ---------------------------------------------------------------------------
# Registry used by the interface
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Algorithm:
    key: str
    short: str
    full: str
    kind: str
    needs_priority: bool = False
    needs_quantum: bool = False


ALGORITHMS: List[Algorithm] = [
    Algorithm("fcfs", "FCFS", "First Come First Served", "Non-preemptive"),
    Algorithm("sjf_np", "SJF non-preemptive", "Shortest Job First", "Non-preemptive"),
    Algorithm("sjf_p", "SJF preemptive", "Shortest Remaining Time First", "Preemptive"),
    Algorithm("prio_np", "Priority non-preemptive", "Priority Scheduling", "Non-preemptive", needs_priority=True),
    Algorithm("prio_p", "Priority preemptive", "Priority Scheduling", "Preemptive", needs_priority=True),
    Algorithm("rr", "Round Robin", "Round Robin", "Preemptive", needs_quantum=True),
]

_BY_KEY = {a.key: a for a in ALGORITHMS}


def algorithm(key: str) -> Algorithm:
    return _BY_KEY[key]


def solve(key: str, processes: List[Process], quantum: Optional[int] = None) -> Schedule:
    if not processes:
        raise ValueError("there are no processes to schedule")

    if key == "fcfs":
        frames = fcfs(processes)
    elif key == "sjf_np":
        frames = sjf_non_preemptive(processes)
    elif key == "sjf_p":
        frames = sjf_preemptive(processes)
    elif key == "prio_np":
        frames = priority_non_preemptive(processes)
    elif key == "prio_p":
        frames = priority_preemptive(processes)
    elif key == "rr":
        if quantum is None:
            raise ValueError("round robin needs a time quantum")
        frames = round_robin(processes, quantum)
    else:
        raise ValueError("unknown algorithm: %s" % key)

    spec = _BY_KEY[key]
    return Schedule(
        key=key,
        algorithm=spec.short,
        processes=list(processes),
        frames=frames,
        quantum=quantum if spec.needs_quantum else None,
    )
