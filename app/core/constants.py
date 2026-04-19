"""
Application-wide constants.
"""

# ── Enrollment ────────────────────────────────────────────────────────────────

# Cumulative GPA threshold for taking extra credits
# Below this threshold: 18 cr/semester cap; at or above: 21 cr/semester cap
GPA_HIGH_THRESHOLD: float = 3.0
MAX_CREDITS_STANDARD: int = 18
MAX_CREDITS_HIGH_GPA: int = 21

# Grade → GPA points (W and I excluded — they don't count toward GPA)
GRADE_POINTS: dict[str, float] = {
    "A+": 4.0, "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0, "D-": 0.7,
    "F":  0.0,
}

# Grades that mark the enrollment as completed (passing)
PASSING_GRADES = frozenset({"A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-"})

# ── Section rank permissions ──────────────────────────────────────────────────
#
#  lecture  → assistant_professor, associate_professor, professor
#  tutorial → teaching_assistant
#  lab      → teaching_assistant
#
SECTION_TYPE_ALLOWED_RANKS: dict[str, frozenset[str]] = {
    "lecture":  frozenset({"assistant_professor", "associate_professor", "professor"}),
    "tutorial": frozenset({"teaching_assistant"}),
    "lab":      frozenset({"teaching_assistant"}),
}

# Short abbreviations used when generating section codes (CS201-LEC-01, etc.)
SECTION_TYPE_ABBREV: dict[str, str] = {
    "lecture":  "LEC",
    "tutorial": "TUT",
    "lab":      "LAB",
}
