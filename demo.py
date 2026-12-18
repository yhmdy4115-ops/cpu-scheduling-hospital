import scheduler as core

PATIENTS = [
    core.Process("P1", 0, 5, 2, 0),
    core.Process("P2", 1, 3, 3, 1),
    core.Process("P3", 2, 8, 1, 2),
    core.Process("P4", 3, 2, 1, 3),
    core.Process("P5", 4, 4, 3, 4),
]


def show(schedule):
    rows = schedule.rows()
    uses_priority = any(p.priority for p in schedule.processes)
    print(schedule.algorithm + ("" if schedule.quantum is None else "  (quantum %d)" % schedule.quantum))
    header = "%-4s %8s %6s %11s %11s %8s" % ("", "arrival", "burst", "completion", "turnaround", "waiting")
    if uses_priority:
        header += "   priority"
    print(header)
    for row in rows:
        line = "%-4s %8d %6d %11d %11d %8d" % (row["pid"], row["arrival"], row["burst"],
                                                row["completion"], row["turnaround"], row["waiting"])
        if uses_priority:
            patient = [p for p in schedule.processes if p.pid == row["pid"]][0]
            line += "   %8d" % patient.priority
        print(line)
    print("average turnaround %.2f   average waiting %.2f   total time %d" %
          (schedule.avg_turnaround, schedule.avg_waiting, schedule.makespan))
    order = "  ".join("%s[%d-%d]" % (s.pid, s.start, s.end) for s in schedule.segments)
    print("gantt: " + order)
