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

5. From the report, **Compare all six** opens the comparison page: the same patients run
   through every algorithm, the ones you ran and the ones you did not, with the full
   table for each and the lowest average waiting marked.

| Key | Does |
| --- | --- |
| Space | pause or resume |
| 1 2 3 | 1x, 2x, 4x speed |
| R | replay the same patients |
| Tab | open the report, once the shift is over |
| C | open the comparison page, once the shift is over |
| Esc | close the report, go back a page, or go back to the setup screen |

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

**Comparison** - the same patients through all six algorithms, the ones that were run
and the ones that were not. Every row is computed by the same engine, so nothing is
estimated: pick a row (or press 1 to 6) and its full table, averages and Gantt strip
appear on the right. The row with the lowest average waiting is marked, and if two
algorithms tie, both are marked. **Back to the report** returns to the shift and
**New shift** returns to the setup screen.

![The comparison page](screenshots/comparison.png)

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

## الملفات

المشروع مقسوم ستة أجزاء. الملفات اللي عليها الدرجة الحقيقية هي المحرّك، وشاشة الإدخال، وشاشة القسم، والنوتبوك - الباقي مساعد.

### نقطة البداية

| الملف | إيه اللي بيعمله |
| --- | --- |
| `main.py` | بيفتح البرنامج، وبيقول للمستخدم ينزّل pygame إزاي لو مش موجود |

### محرّك الجدولة (أهم جزء)

| الملف | إيه اللي بيعمله |
| --- | --- |
| `scheduler.py` | الخوارزميات الستة نفسها، وبيحسب لكل مريض CT و TAT و WT، ومتوسطاتهم، وشريط الـ Gantt |

### الشاشات والواجهة

| الملف | إيه اللي بيعمله |
| --- | --- |
| `setup_screen.py` | شاشة البداية: الفريق، وعدد المرضى، وجدول الإدخال، واختيار الخوارزمية، وكل رسايل الخطأ |
| `er.py` | قسم الطوارئ نفسه: حركة المرضى، وغرفة العلاج، والشريط الزمني، والتقرير النهائي |
| `comparison.py` | صفحة المقارنة: الستة كلهم على نفس المرضى، بجداولهم ومتوسطاتهم |
| `ui.py` | الأزرار وخانات الكتابة والبانلات - الحاجات اللي الشاشتين بيستخدموها |
| `theme.py` | الألوان والمقاسات اللي الشكل كله مبني عليها |
| `game.py` | الشباك والتنقل بين الشاشتين وحلقة الرسم |

### ملفات مساعدة

| الملف | إيه اللي بيعمله |
| --- | --- |
| `team.py` | أسماء الفريق وأرقامهم الجامعية - مكان واحد بس |
| `make_names.py` | بيرسم الأسماء العربية صور جاهزة في `assets/team/`، لأن pygame مش بيوصل الحروف |
| `assets/team/` | صور الأسماء الستة اللي شاشة البداية بتعرضها |
| `demo.py` | المرضى اللي في النوتبوك ودالة طباعة الجدول |

### النوتبوك

| الملف | إيه اللي بيعمله |
| --- | --- |
| `CPU-Scheduling-Hospital.ipynb` | شرح خلية خلية: خلية لكل خوارزمية بتطبع الجدول والمتوسطات وترتيب الـ Gantt، وآخر خلية بتفتح البرنامج |

### الاختبار والتوثيق

| الملف | إيه اللي بيعمله |
| --- | --- |
| `selftest.py` | 18 اختبار على الأرقام المحسوبة بالإيد، بيتأكد إن المحرّك صح |
| `requirements.txt` | المكتبة الوحيدة اللي البرنامج محتاجها |
| `README.md` | الملف اللي بتقراه ده |
| `screenshots/` | صور الشاشات اللي فوق |

## Team

| Name | Student ID |
| --- | --- |
| يوسف حمدي ميخائيل فريد | 240100765 |
| محمود علي محمود بدران | 240100064 |
| شهد محمد بدوي ابوسيف | 240100695 |
| علياء خالد رمضان جابر | 240100201 |
| يوسف هاني ربيع علي | 240100744 |
| يوأنس جرجس ولسن جرجس | 240100244 |

The names are Arabic, and pygame cannot join Arabic letters, so the setup screen draws
them from the PNGs in `assets/team/`. `make_names.py` regenerates those images from
`team.py`, so changing a name is one command:

```
pip install pillow
python make_names.py
```

If an image is missing the screen falls back to drawing the plain text, so the app still
opens.
