"""Checks the scheduling numbers against results worked out by hand.

Run it with:  python selftest.py
"""

import scheduler as core

CASES = [
    {
        "name": "three processes, staggered arrivals",
        "processes": [(0, 5, 3), (1, 3, 1), (2, 8, 2)],
        "expected": {
            "fcfs":    ({"P1": 5, "P2": 8, "P3": 16}, {"P1": 0, "P2": 4, "P3": 6}),
            "sjf_np":  ({"P1": 5, "P2": 8, "P3": 16}, {"P1": 0, "P2": 4, "P3": 6}),
            "sjf_p":   ({"P1": 8, "P2": 4, "P3": 16}, {"P1": 3, "P2": 0, "P3": 6}),
            "prio_np": ({"P1": 5, "P2": 8, "P3": 16}, {"P1": 0, "P2": 4, "P3": 6}),
            "prio_p":  ({"P1": 16, "P2": 4, "P3": 12}, {"P1": 11, "P2": 0, "P3": 2}),
            "rr":      ({"P1": 12, "P2": 9, "P3": 16}, {"P1": 7, "P2": 5, "P3": 6}),
        },
        "quantum": 2,
    },
    {
        "name": "idle start and a burst tie",
        "processes": [(2, 4, 2), (2, 4, 1), (6, 2, 1)],
        "expected": {
            "fcfs":    ({"P1": 6, "P2": 10, "P3": 12}, {"P1": 0, "P2": 4, "P3": 4}),
            "sjf_np":  ({"P1": 6, "P2": 12, "P3": 8}, {"P1": 0, "P2": 6, "P3": 0}),
            "sjf_p":   ({"P1": 6, "P2": 12, "P3": 8}, {"P1": 0, "P2": 6, "P3": 0}),
            "prio_np": ({"P1": 12, "P2": 6, "P3": 8}, {"P1": 6, "P2": 0, "P3": 0}),
            "prio_p":  ({"P1": 12, "P2": 6, "P3": 8}, {"P1": 6, "P2": 0, "P3": 0}),
            "rr":      ({"P1": 9, "P2": 12, "P3": 11}, {"P1": 3, "P2": 6, "P3": 3}),
        },
        "quantum": 3,
    },
    {
        "name": "one process that arrives late",
        "processes": [(7, 3, 1)],
        "expected": {
            "fcfs":    ({"P1": 10}, {"P1": 0}),
            "sjf_np":  ({"P1": 10}, {"P1": 0}),
            "sjf_p":   ({"P1": 10}, {"P1": 0}),
            "prio_np": ({"P1": 10}, {"P1": 0}),
            "prio_p":  ({"P1": 10}, {"P1": 0}),
            "rr":      ({"P1": 10}, {"P1": 0}),
        },
        "quantum": 2,
    },
]


def build(rows):
    return [core.Process("P%d" % (index + 1), arrival, burst, priority, index)
            for index, (arrival, burst, priority) in enumerate(rows)]


def check_schedule(schedule, label):
    problems = []
    for process in schedule.processes:
        ct = schedule.completion[process.pid]
        tat = schedule.turnaround[process.pid]
        wt = schedule.waiting[process.pid]
        if tat != ct - process.arrival:
            problems.append("%s: turnaround of %s is not completion minus arrival" % (label, process.pid))
        if wt != tat - process.burst:
            problems.append("%s: waiting of %s is not turnaround minus burst" % (label, process.pid))
        if ct < process.arrival + process.burst:
            problems.append("%s: %s finished before it could run" % (label, process.pid))

    total = sum(segment.end - segment.start for segment in schedule.segments)
    if total != schedule.busy_time:
        problems.append("%s: the blocks do not add up to the total burst time" % label)

    previous_end = 0
    for segment in schedule.segments:
        if segment.start < previous_end:
            problems.append("%s: blocks overlap at time %d" % (label, segment.start))
        previous_end = segment.end
    return problems


def main():
    passed = 0
    failed = 0
    for case in CASES:
        processes = build(case["processes"])
        for key, (completion, waiting) in case["expected"].items():
            label = "%s / %s" % (case["name"], core.algorithm(key).short)
            schedule = core.solve(key, processes, case["quantum"])
            problems = check_schedule(schedule, label)
            if schedule.completion != completion:
                problems.append("%s: completion times are %s, expected %s"
                                % (label, schedule.completion, completion))
            if schedule.waiting != waiting:
                problems.append("%s: waiting times are %s, expected %s"
                                % (label, schedule.waiting, waiting))
            if problems:
                failed += 1
                for problem in problems:
                    print("FAIL  " + problem)
            else:
                passed += 1
                print("ok    " + label)

    print("")
    print("%d checks passed, %d failed" % (passed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
