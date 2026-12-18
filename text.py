"""Interface text in English and Arabic.

The app opens in English. ``toggle()`` switches to Arabic, which needs the
shaping packages in requirements.txt: pygame draws one letter at a time and
cannot join Arabic letters by itself, so every string is shaped here before
it reaches the screen.

English is the key language: ``T("Start shift")`` returns the same string in
English, so the English build is unchanged, and the Arabic entry for it when
Arabic is on.
"""

LANG = "en"

NEEDS_PACKAGES = ("Arabic needs arabic-reshaper and python-bidi. "
                  "Run: pip install -r requirements.txt")
NEEDS_FONT = ("Arabic needs a font on this machine. "
              "Install one, for example Noto Naskh Arabic.")

ARABIC = {
    # setup screen
    "Emergency Department: every patient is a process, every treatment is a burst":
        "قسم الطوارئ: كل مريض عملية، وكل علاج هو وقت تنفيذ",
    "Operating Systems project": "مشروع نظم التشغيل",
    "six CPU scheduling algorithms": "ستة خوارزميات جدولة للمعالج",
    "Team": "الفريق",
    "ID: ______": "الرقم: ______",
    "How it works": "كيف يعمل",
    "Arrival time": "وقت الوصول",
    "when the patient walks in": "عند دخول المريض",
    "Burst time": "وقت التنفيذ",
    "how long the treatment takes": "مدة العلاج",
    "The algorithm": "الخوارزمية",
    "decides who is treated next": "تحدد من يُعالَج تاليًا",
    "Wait, turnaround and completion": "الانتظار والإنجاز والاكتمال",
    "times are shown for every patient.": "تظهر لكل مريض.",
    "Patients": "المرضى",
    "How many patients?": "عدد المرضى؟",
    "type a number from 1 to %d": "اكتب رقمًا من 1 إلى %d",
    "Algorithm": "الخوارزمية",
    "priority 1 = first": "الأولوية 1 = الأول",
    "preemptive": "preemptive",
    "non-preemptive": "non-preemptive",
    "no priority needed": "لا تحتاج أولوية",
    "time quantum": "شريحة الوقت",
    "Time quantum": "شريحة الوقت",
    "how long one turn at the counter lasts": "مدة دور واحد في غرفة العلاج",
    "Enter starts, Tab moves between boxes": "Enter يبدأ، و Tab ينقل بين الخانات",
    "Start shift": "ابدأ الوردية",
    "Example": "مثال",
    "Clear": "مسح",
    "Priority": "الأولوية",
    # setup errors
    "%s for %s is empty.": "%s لـ %s فارغ.",
    "%s for %s must be a whole number.": "%s لـ %s يجب أن يكون عددًا صحيحًا.",
    "%s for %s must be at least %d.": "%s لـ %s يجب ألا يقل عن %d.",
    "%s for %s is too large (the limit is %d).": "%s لـ %s كبير جدًا (الحد الأقصى %d).",
    "%s for %s must be 1, 2 or 3.": "%s لـ %s يجب أن يكون 1 أو 2 أو 3.",
    "The time quantum is empty.": "شريحة الوقت فارغة.",
    "The time quantum must be at least 1.": "شريحة الوقت يجب ألا تقل عن 1.",
    "The time quantum is too large (the limit is %d).":
        "شريحة الوقت كبيرة جدًا (الحد الأقصى %d).",
    "How many patients? Type a number from 1 to %d.":
        "عدد المرضى؟ اكتب رقمًا من 1 إلى %d.",
    "The department holds at most %d patients.": "القسم يستوعب %d مريضًا كحد أقصى.",

    # ward
    "Pause": "إيقاف مؤقت",
    "Resume": "متابعة",
    "Replay": "إعادة",
    "New shift": "وردية جديدة",
    "Full report": "التقرير الكامل",
    "paused": "متوقف",
    "%gx speed": "سرعة %gx",
    "shift complete": "انتهت الوردية",
    "EMERGENCY": "الطوارئ",
    "waiting room": "غرفة الانتظار",
    "TRIAGE": "الفرز",
    "critical": "حرج",
    "serious": "خطير",
    "stable": "مستقر",
    "TODAY'S RULE": "قاعدة اليوم",
    "waiting time = minutes in the waiting room":
        "وقت الانتظار = الدقائق في غرفة الانتظار",
    "turnaround = arrival to discharge": "وقت الإنجاز = من الوصول إلى الخروج",
    "ENTRANCE": "المدخل",
    "+%d more waiting": "+%d في الانتظار",
    "%d min left": "باقي %d دقيقة",
    "TREATMENT TIMELINE": "الخط الزمني للعلاج",
    "one block per turn in the treatment room": "مربع لكل دور في غرفة العلاج",
    "idle %d · busy %d · switches %d": "خامل %d · مشغول %d · تبديلات %d",
    "IN TREATMENT": "تحت العلاج",
    "%d of %d min left": "باقي %d من %d دقيقة",
    "arrived t=%d": "وصل عند t=%d",
    "the treatment room is empty": "غرفة العلاج فارغة",
    "RESULTS": "النتائج",
    "as they finish": "حسب الانتهاء",
    "WAITING ROOM, NEXT FIRST": "غرفة الانتظار، التالي أولًا",
    "burst %d": "تنفيذ %d",
    "+%d more": "+%d أخرى",
    "average": "المتوسط",
    "%d of %d patients discharged": "%d من %d مريض خرجوا",
    "Space pauses · 1 2 3 change speed · R replays · Esc goes back":
        "مسافة للإيقاف · 1 2 3 للسرعة · R للإعادة · Esc للرجوع",
    "SHIFT COMPLETE": "انتهت الوردية",
    "time quantum %d": "شريحة الوقت %d",
    "%d patients, %s": "%d مرضى، %s",
    "%d patient, %s": "%d مريض، %s",

    # report / comparison table columns
    "Arrival": "الوصول",
    "Burst": "التنفيذ",
    "Completion": "الاكتمال",
    "Turnaround": "الإنجاز",
    "Waiting": "الانتظار",
    "Average": "المتوسط",

    # comparison screen
    "Comparison: the same %d patients through all six algorithms":
        "المقارنة: %d مرضى عبر الخوارزميات الستة",
    "Comparison: the same %d patient through all six algorithms":
        "المقارنة: %d مريض عبر الخوارزميات الستة",
    "lowest average waiting is marked": "أقل متوسط انتظار معلَّم",
    "Average waiting": "متوسط الانتظار",
    "avg turnaround %s": "متوسط الإنجاز %s",
    "avg waiting": "متوسط الانتظار",
    "avg turnaround": "متوسط الإنجاز",
    "you ran this": "شغّلتها",
    "lowest waiting": "أقل انتظار",
    "Priorities are 0 for every patient, so both priority algorithms fall back to "
    "arrival order.":
        "الأولويات صفر لكل مريض، فخوارزميتا الأولوية ترجعان لترتيب الوصول.",
    "Priority algorithms use the priority numbers from the shift you ran.":
        "خوارزميات الأولوية تستخدم أرقام الأولوية من الوردية التي شغّلتها.",
    "Patient table": "جدول المرضى",
    "this is the shift you just ran": "هذه هي الوردية التي شغّلتها",
    "you did not run this one, so it is computed here":
        "هذه ليست الوردية التي شغّلتها، فهي محسوبة هنا",
    "same patients, %s": "نفس المرضى، %s",
    "waiting = turnaround - burst   ·   turnaround = completion - arrival":
        "الانتظار = الإنجاز − التنفيذ   ·   الإنجاز = الاكتمال − الوصول",
    "HOW THIS ONE CHOOSES": "كيف تختار هذه الخوارزمية",
    "click a row or press 1-6 to switch   ·   Esc goes back to the report":
        "اضغط صفًا أو 1-6 للتبديل   ·   Esc يرجع إلى التقرير",
    "Back to the report": "رجوع إلى التقرير",
    "CPU busy %d%%   ·   total time %d   ·   idle %d   ·   switches %d":
        "المعالج مشغول %d بالمئة   ·   الزمن الكلي %d   ·   خامل %d   ·   تبديلات %d",

    # report overlay buttons and algorithm notes
    "Run it again": "شغّلها مرة أخرى",
    "Close": "إغلاق",
    "Compare all six": "قارن الستة",
    "Whoever walked in first is served first.": "من دخل أولًا يُعالَج أولًا.",
    "The shortest treatment goes next, and it is not interrupted.":
        "أقصر علاج هو التالي، ولا يُقاطَع.",
    "The shortest remaining treatment wins, so a quick patient can jump in.":
        "أقصر وقت متبقٍّ يفوز، فيمكن لمريض سريع أن يسبق.",
    "The lowest priority number goes next, with no interruptions.":
        "أقل رقم أولوية هو التالي، بدون مقاطعة.",
    "The lowest priority number wins, even mid treatment.":
        "أقل رقم أولوية يفوز حتى في منتصف العلاج.",
    "One turn each, then back of the line.": "دور لكل مريض، ثم يعود لآخر الطابور.",

    # the two pills
    "Light": "فاتح",
    "Dark": "غامق",
}

_cache = {}


ARABIC_RANGES = (
    ("\u0600", "\u06ff"),   # Arabic
    ("\u0750", "\u077f"),   # Arabic Supplement
    ("\u08a0", "\u08ff"),   # Arabic Extended-A
    ("\ufb50", "\ufdff"),   # Arabic Presentation Forms-A
    ("\ufe70", "\ufeff"),   # Arabic Presentation Forms-B
)


def has_arabic(message):
    for character in message:
        for low, high in ARABIC_RANGES:
            if low <= character <= high:
                return True
    return False


def available():
    """True when the shaping packages are installed."""
    try:
        import arabic_reshaper  # noqa: F401
        from bidi.algorithm import get_display  # noqa: F401
    except Exception:
        return False
    return True


def _shapers():
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
    except Exception:
        raise RuntimeError(NEEDS_PACKAGES)
    return arabic_reshaper, get_display


def shape(message):
    """Join the Arabic letters and put them in visual order.

    Any string with Arabic letters is shaped, whatever the interface
    language is, so the small "عربي" pill reads correctly in English too.
    """
    if not has_arabic(message):
        return message
    if message in _cache:
        return _cache[message]
    reshaper, get_display = _shapers()
    result = get_display(reshaper.reshape(message))
    _cache[message] = result
    return result


def apply(lang):
    """Switch the interface language. Raises if Arabic cannot be drawn."""
    global LANG
    if lang == "ar" and not available():
        raise RuntimeError(NEEDS_PACKAGES)
    LANG = "ar" if lang == "ar" else "en"
    _cache.clear()
    return LANG


def toggle():
    return apply("en" if LANG == "ar" else "ar")


def T(message):
    """The message in the current language."""
    if LANG != "ar":
        return message
    return ARABIC.get(message, message)


def rtl():
    return LANG == "ar"
