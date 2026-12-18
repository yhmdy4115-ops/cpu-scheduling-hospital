# CPU Scheduling GUI - Emergency Department

An Operating Systems project that shows six CPU scheduling algorithms running as an
emergency department. Every patient is a process, every treatment is a burst, and the
chosen algorithm decides who gets the treatment room next.

The whole simulation is visual: patients walk in, sit in the waiting room, get called
into treatment, and the waiting, turnaround and completion times fill in while the
shift runs.

![Setup screen](screenshots/setup.png)

## Running it

```
pip install -r requirements.txt
python main.py
```

Python 3.8 or newer and pygame 2.6.1. The window opens at 1280x800 and scales down to
fit smaller screens.

## The notebook

`CPU-Scheduling-Hospital.ipynb` walks through the same engine one algorithm at a time,
for explaining the project out loud: the sample patients, then a cell per algorithm
that prints the per-patient table, the averages and the Gantt order. Every cell runs on
its own, so any single algorithm can be shown without running the ones before it. The
last cell opens the GUI from inside the notebook.

```
jupyter notebook CPU-Scheduling-Hospital.ipynb
```

## How to use it

1. Type how many patients there are (1 to 20).
2. Type the arrival time and the burst time for each patient. The two priority
   algorithms also ask for a triage level, and Round Robin asks for a time quantum.
3. Pick one of the six algorithms.
4. Press **Start shift**.

The shift plays out in real time. **Pause** stops the clock, **1x / 2x / 4x** change the
speed, **Replay** runs the same patients again, and **New shift** goes back to the setup
screen. When the last patient is discharged a report opens with the full table.

| Key | Does |
| --- | --- |
| Space | pause or resume |
| 1 2 3 | 1x, 2x, 4x speed |
| R | replay the same patients |
| Tab | open the report |
| Esc | close the report, or go back to the setup screen |

## Screens

**Setup screen** - the team, the patient table, and the six algorithms. The selected
algorithm is outlined in amber and its rule is written underneath, so the screen always
says which algorithm it is set to. FCFS is selected when the program opens.

**The ward** - patients walk in through the entrance and sit in the waiting room chairs
in arrival order. The patient in treatment lies on the bed with a live vitals trace
beside them, and the doctor stands at the bed. The header badge and the whiteboard both
name the algorithm currently running, and the patient being treated carries their id
and the treatment minutes they have left.

![The ward mid-shift](screenshots/ward.png)

**Report** - opens at the end of the shift with the per-patient table (arrival, burst,
completion, turnaround, waiting), the averages, the finished Gantt strip, and how much
of the shift the CPU was busy.

![The report](screenshots/results.png)

## How the ward maps to CPU scheduling

| Emergency department | CPU scheduling |
| --- | --- |
| Patient | Process |
| Walking into the waiting room | Arrival time |
| Treatment minutes | Burst time |
| Triage level (1 critical, 2 serious, 3 stable) | Priority |
| Waiting room chairs | Ready queue |
| Treatment room and doctor | CPU |
| Time spent in the waiting room | Waiting time (WT) |
| Arrival to discharge | Turnaround time (TAT) |
| The moment of discharge | Completion time (CT) |

Triage levels follow the usual convention: level 1 is treated first. The three triage
levels have their own colours on the ward and in the legend, so critical, serious and
stable patients are easy to tell apart.

## The six algorithms

| # | Algorithm | What the ward does |
| --- | --- | --- |
| 1 | FCFS | Whoever walked in first is treated first |
| 2 | SJF non-preemptive | The shortest treatment goes next and is not interrupted |
| 3 | SJF preemptive (SRTF) | The shortest remaining treatment wins, so a quick patient can jump in |
| 4 | Priority non-preemptive | The lowest triage number goes next, with no interruptions |
| 5 | Priority preemptive | The lowest triage number wins, even mid treatment |
| 6 | Round Robin | One time slice each, then back to the waiting room |

The waiting room list in the side panel is drawn in the order the algorithm will call
patients next, and the Gantt strip shows exactly which patient held the treatment room
at each minute.

## Files

| File | Contents |
| --- | --- |
| `main.py` | starts the program |
| `game.py` | the window, the two screens, and the main loop |
| `setup_screen.py` | the setup screen and all the input checking |
| `er.py` | the emergency department simulation and the report |
| `scheduler.py` | the six algorithms, the timeline, and the waiting/turnaround/completion times |
| `ui.py` | buttons, text boxes, panels and the small drawing helpers |
| `theme.py` | the colours and the layout constants |
| `team.py` | the team names and student IDs |
| `selftest.py` | checks the scheduling maths against hand-worked examples |
| `demo.py` | the sample patients and the printout the notebook uses |
| `CPU-Scheduling-Hospital.ipynb` | the walkthrough notebook |

## Team

| Name | Student ID |
| --- | --- |
| يوسف حمدي ميخائيل فريد | |
| محمود علي محمود بدران | |
| شهد محمد بدوي ابوسيف | |
| علياء خالد رمضان جابر | |
| يوسف هاني ربيع علي | |
| يوأنس جرجس ولسن جرجس | 240100244 |

The five blank IDs are shown as `ID: ______` on the setup screen. Fill them in
`team.py` before handing the project in.

The names are Arabic, and pygame cannot join Arabic letters, so the setup screen draws
them from the PNGs in `assets/team/`. `make_names.py` regenerates those images from
`team.py`, so changing a name is one command:

```
pip install pillow
python make_names.py
```

If an image is missing the screen falls back to drawing the plain text, so the app still
opens.
