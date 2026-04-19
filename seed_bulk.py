"""
Bulk seed: adds departments, semesters, instructors, courses, students,
sections, and enrollments to bring total records well above 100.
Run: python seed_bulk.py
"""
import asyncio
import random
from datetime import date, time, datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.models.course import Course
from app.models.course_allowed_department import CourseAllowedDepartment
from app.models.course_prerequisite import CoursePrerequisite
from app.models.department import Department
from app.models.enrollment import Enrollment
from app.models.instructor import Instructor
from app.models.section import Section
from app.models.section_enrollment import SectionEnrollment
from app.models.semester import Semester
from app.models.student import Student

settings = get_settings()
engine = create_async_engine(settings.DATABASE_URL, echo=False)
DB = async_sessionmaker(engine, expire_on_commit=False)

random.seed(42)

GRADE_POINTS = {
    "A+": 4.0, "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0, "D-": 0.7,
    "F":  0.0,
}

GOOD_GRADES  = ["A+", "A", "A", "A-", "B+", "B", "B-"]
MID_GRADES   = ["B", "B-", "C+", "C", "C-"]
POOR_GRADES  = ["C", "D+", "D", "D-", "F"]
ALL_GRADES   = GOOD_GRADES + MID_GRADES + POOR_GRADES

DAYS = ["sunday", "monday", "tuesday", "wednesday", "thursday"]

# Time slots that don't overlap
SLOTS = [
    (time(8,  0), time(9,  30)),
    (time(10, 0), time(11, 30)),
    (time(12, 0), time(13, 30)),
    (time(14, 0), time(15, 30)),
    (time(16, 0), time(17, 30)),
]


# ── helpers ───────────────────────────────────────────────────────────────────

def grade_status(g: str | None) -> str:
    if g is None:      return "active"
    if g == "W":       return "withdrawn"
    if g == "I":       return "active"
    if g == "F":       return "failed"
    return "completed"


async def lookup(db, model, **kw):
    col, val = next(iter(kw.items()))
    r = await db.execute(select(model).where(getattr(model, col) == val))
    return r.scalar_one_or_none()


async def seed():
    async with DB() as db:

        # ══════════════════════════════════════════════════════════════════════
        # 1.  DEPARTMENTS  (4 new)
        # ══════════════════════════════════════════════════════════════════════
        new_depts = [
            Department(name="Engineering",          code="ENGR"),
            Department(name="Biology",              code="BIO"),
            Department(name="Business",             code="BUSI"),
            Department(name="Information Technology", code="IT"),
        ]
        db.add_all(new_depts)
        await db.flush()
        engr_dept, bio_dept, busi_dept, it_dept = new_depts

        # fetch existing
        cs_dept   = await lookup(db, Department, code="CS")
        math_dept = await lookup(db, Department, code="MATH")
        phys_dept = await lookup(db, Department, code="PHYS")
        lang_dept = await lookup(db, Department, code="LANG")
        arts_dept = await lookup(db, Department, code="ARTS")

        all_depts = [cs_dept, math_dept, phys_dept, lang_dept, arts_dept,
                     engr_dept, bio_dept, busi_dept, it_dept]

        # ══════════════════════════════════════════════════════════════════════
        # 2.  SEMESTERS  (2 new: S03 past, S04 active)
        # ══════════════════════════════════════════════════════════════════════
        s03 = Semester(name="Session 03", year=2025,
                       start_date=date(2025, 9,  1), end_date=date(2026, 1, 20),
                       is_active=False)
        s04 = Semester(name="Session 04", year=2026,
                       start_date=date(2026, 2,  1), end_date=date(2026, 6, 20),
                       is_active=True)
        db.add_all([s03, s04])
        await db.flush()

        s01 = await lookup(db, Semester, name="Session 01")
        s02 = await lookup(db, Semester, name="Session 02")

        # ══════════════════════════════════════════════════════════════════════
        # 3.  INSTRUCTORS  (8 new)
        # ══════════════════════════════════════════════════════════════════════
        new_instructors = [
            Instructor(first_name="David",   last_name="Lee",
                       hire_date=date(2009,8,1), employment_type="full_time",
                       rank="professor",           department_id=cs_dept.id),
            Instructor(first_name="Ravi",    last_name="Patel",
                       hire_date=date(2011,8,1), employment_type="full_time",
                       rank="professor",           department_id=engr_dept.id),
            Instructor(first_name="Li",      last_name="Chen",
                       hire_date=date(2014,8,1), employment_type="full_time",
                       rank="associate_professor", department_id=bio_dept.id),
            Instructor(first_name="Emma",    last_name="White",
                       hire_date=date(2017,8,1), employment_type="full_time",
                       rank="assistant_professor", department_id=busi_dept.id),
            Instructor(first_name="Omar",    last_name="Hassan",
                       hire_date=date(2019,8,1), employment_type="full_time",
                       rank="assistant_professor", department_id=it_dept.id),
            Instructor(first_name="Sofia",   last_name="Martinez",
                       hire_date=date(2021,9,1), employment_type="part_time",
                       rank="teaching_assistant",  department_id=math_dept.id),
            Instructor(first_name="Noah",    last_name="Davis",
                       hire_date=date(2022,9,1), employment_type="part_time",
                       rank="teaching_assistant",  department_id=cs_dept.id),
            Instructor(first_name="Aisha",   last_name="Noor",
                       hire_date=date(2020,8,1), employment_type="full_time",
                       rank="lecturer",            department_id=cs_dept.id),
        ]
        db.add_all(new_instructors)
        await db.flush()
        prof_lee, prof_patel, prof_chen, prof_white, prof_hassan, \
            ta_martinez, ta_davis, lect_noor = new_instructors

        prof_smith  = await lookup(db, Instructor, last_name="Smith")
        prof_taylor = await lookup(db, Instructor, last_name="Taylor")
        prof_wilson = await lookup(db, Instructor, last_name="Wilson")
        prof_garcia = await lookup(db, Instructor, last_name="Garcia")
        ta_brown    = await lookup(db, Instructor, last_name="Brown")

        # ══════════════════════════════════════════════════════════════════════
        # 4.  COURSES  (18 new)
        # ══════════════════════════════════════════════════════════════════════
        new_courses_data = [
            # CS
            dict(code="CSCI301", name="Data Structures",              credits=3, has_lecture=True, has_tutorial=True, has_lab=False),
            dict(code="CSCI302", name="Algorithms",                   credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="CSCI311", name="Database Systems",             credits=3, has_lecture=True, has_tutorial=False,has_lab=True),
            dict(code="CSCI321", name="Computer Networks",            credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="CSCI401", name="Operating Systems",            credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="CSCI450", name="Software Engineering",         credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="CSCI490", name="Capstone Project",             credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            # MATH
            dict(code="MATH112", name="Calculus II",                  credits=4, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="MATH211", name="Linear Algebra",               credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="MATH221", name="Discrete Mathematics",         credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            # PHYS
            dict(code="PHYS102", name="Physics II",                   credits=4, has_lecture=True, has_tutorial=False,has_lab=False),
            # ENGR
            dict(code="ENGR101", name="Engineering Fundamentals",     credits=3, has_lecture=True, has_tutorial=False,has_lab=True),
            dict(code="ENGR201", name="Circuit Analysis",             credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            # BIO
            dict(code="BIO101",  name="Introduction to Biology",      credits=3, has_lecture=True, has_tutorial=False,has_lab=True),
            dict(code="BIO201",  name="Cell Biology",                 credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            # BUSI
            dict(code="BUSI101", name="Business Fundamentals",        credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            dict(code="BUSI201", name="Marketing",                    credits=3, has_lecture=True, has_tutorial=False,has_lab=False),
            # IT
            dict(code="IT101",   name="Information Technology Basics", credits=3, has_lecture=True, has_tutorial=False,has_lab=True),
        ]
        courses_map: dict[str, Course] = {}
        for d in new_courses_data:
            c = Course(**d)
            db.add(c)
            courses_map[d["code"]] = c
        await db.flush()

        # fetch existing courses
        for code in ("CSCI101","CSCI201","CSCI205","CSCI479","ARTS105",
                     "ENGL-102","MATH111","PHYS101C","SPAN-101"):
            courses_map[code] = await lookup(db, Course, code=code)

        # ── Prerequisites ─────────────────────────────────────────────────────
        existing_prereqs = (await db.execute(select(CoursePrerequisite))).scalars().all()
        added_prereqs: set[tuple] = {(r.course_id, r.prerequisite_id) for r in existing_prereqs}

        prereq_pairs = [
            ("CSCI301", "CSCI201"),
            ("CSCI302", "CSCI301"),
            ("CSCI311", "CSCI201"),
            ("CSCI321", "CSCI205"),
            ("CSCI401", "CSCI301"),
            ("CSCI450", "CSCI301"),
            ("CSCI490", "CSCI450"),
            ("MATH112", "MATH111"),
            ("PHYS102", "PHYS101C"),
            ("ENGR201", "ENGR101"),
            ("BIO201",  "BIO101"),
            ("BUSI201", "BUSI101"),
        ]
        for child_code, parent_code in prereq_pairs:
            key = (courses_map[child_code].id, courses_map[parent_code].id)
            if key not in added_prereqs:
                added_prereqs.add(key)
                db.add(CoursePrerequisite(
                    course_id=courses_map[child_code].id,
                    prerequisite_id=courses_map[parent_code].id,
                ))
        await db.flush()

        # ── Allowed departments ───────────────────────────────────────────────
        # Map: dept → list of course codes it owns/offers
        dept_course_map = {
            cs_dept:   ["CSCI301","CSCI302","CSCI311","CSCI321","CSCI401","CSCI450","CSCI490"],
            math_dept: ["MATH112","MATH211","MATH221"],
            phys_dept: ["PHYS102"],
            engr_dept: ["ENGR101","ENGR201"],
            bio_dept:  ["BIO101","BIO201"],
            busi_dept: ["BUSI101","BUSI201"],
            it_dept:   ["IT101"],
        }
        # CS students can take everything
        cs_extras = ["MATH112","MATH211","MATH221","PHYS102","ENGR101","BIO101","BUSI101","IT101"]
        # IT students can take CS courses
        it_extras = ["CSCI101","CSCI201","CSCI301","CSCI311","IT101"]

        existing_cad = (await db.execute(select(CourseAllowedDepartment))).scalars().all()
        added_cad: set[tuple] = {(r.course_id, r.department_id) for r in existing_cad}

        async def allow(course_code: str, dept: Department, override=None):
            key = (courses_map[course_code].id, dept.id)
            if key in added_cad:
                return
            added_cad.add(key)
            db.add(CourseAllowedDepartment(
                course_id=courses_map[course_code].id,
                department_id=dept.id,
                credits_override=override,
            ))

        for dept, codes in dept_course_map.items():
            for code in codes:
                await allow(code, dept)

        for code in cs_extras:
            await allow(code, cs_dept)
        for code in it_extras:
            await allow(code, it_dept)

        # Also allow gen-ed courses to all depts
        for code in ("ENGL-102","SPAN-101","ARTS105","MATH111","PHYS101C"):
            for dept in all_depts:
                await allow(code, dept)

        await db.flush()

        # ══════════════════════════════════════════════════════════════════════
        # 5.  SECTIONS
        #     S02: sections for new CS/MATH/PHYS courses (already happened)
        #     S03: all main courses
        #     S04: all main courses (active semester)
        # ══════════════════════════════════════════════════════════════════════

        # section_code uniqueness guard
        used_codes: set[tuple] = set()

        def make_section(course: Course, semester: Semester, instructor: Instructor,
                         sec_num: int, sec_type: str, day: str,
                         slot_idx: int, capacity: int = 40) -> Section | None:
            abbrev = {"lecture":"LEC","tutorial":"TUT","lab":"LAB"}[sec_type]
            code = f"{course.code}-{abbrev}-{sec_num:02d}"
            key = (code, semester.id)
            if key in used_codes:
                return None
            used_codes.add(key)
            start, end = SLOTS[slot_idx]
            return Section(
                course_id=course.id, semester_id=semester.id,
                instructor_id=instructor.id,
                section_number=sec_num, section_code=code,
                section_type=sec_type, day_of_week=day,
                start_time=start, end_time=end,
                capacity=capacity,
            )

        # Existing sections already in DB — register their codes
        existing_secs = (await db.execute(select(Section))).scalars().all()
        for s in existing_secs:
            used_codes.add((s.section_code, s.semester_id))

        # course → (lecture_instructor, lab_ta, tutorial_ta)
        lec_by_dept = {
            cs_dept.id:   prof_smith,
            math_dept.id: prof_taylor,
            phys_dept.id: prof_wilson,
            lang_dept.id: prof_garcia,
            arts_dept.id: prof_garcia,
            engr_dept.id: prof_patel,
            bio_dept.id:  prof_chen,
            busi_dept.id: prof_white,
            it_dept.id:   prof_hassan,
        }

        sections_to_add: list[Section] = []

        # Helper: add 2 sections of the same type per semester per course
        def add_course_sections(course: Course, semester: Semester,
                                 lec_instr, ta_instr, day_offset=0):
            d0 = DAYS[(day_offset + 0) % 5]
            d1 = DAYS[(day_offset + 1) % 5]
            d2 = DAYS[(day_offset + 2) % 5]
            d3 = DAYS[(day_offset + 3) % 5]

            # Two lecture sections
            for sec_num, day, slot in [(1, d0, 0), (2, d1, 1)]:
                s = make_section(course, semester, lec_instr, sec_num, "lecture", day, slot)
                if s:
                    sections_to_add.append(s)

            if course.has_tutorial:
                for sec_num, day, slot in [(1, d2, 2), (2, d3, 3)]:
                    s = make_section(course, semester, ta_instr, sec_num, "tutorial", day, slot)
                    if s:
                        sections_to_add.append(s)

            if course.has_lab:
                for sec_num, day, slot in [(1, d2, 3), (2, d3, 4)]:
                    s = make_section(course, semester, ta_instr, sec_num, "lab", day, slot)
                    if s:
                        sections_to_add.append(s)

        # ── S02 sections for new courses ──────────────────────────────────────
        s02_new = [
            ("CSCI301", cs_dept,   prof_smith,  ta_brown,    0),
            ("CSCI302", cs_dept,   prof_lee,    ta_davis,    1),
            ("CSCI311", cs_dept,   prof_smith,  ta_davis,    2),
            ("MATH112", math_dept, prof_taylor, ta_martinez, 3),
            ("MATH211", math_dept, prof_taylor, ta_martinez, 0),
            ("PHYS102", phys_dept, prof_wilson, ta_brown,    1),
            ("ENGR101", engr_dept, prof_patel,  ta_davis,    2),
            ("BIO101",  bio_dept,  prof_chen,   ta_brown,    3),
            ("BUSI101", busi_dept, prof_white,  ta_martinez, 4),
            ("IT101",   it_dept,   prof_hassan, ta_davis,    0),
        ]
        for code, dept, lec, ta, offset in s02_new:
            add_course_sections(courses_map[code], s02, lec, ta, offset)

        # ── S03 sections ──────────────────────────────────────────────────────
        s03_courses = [
            ("CSCI101",  cs_dept,   prof_smith,   ta_brown,    0),
            ("CSCI201",  cs_dept,   prof_lee,     ta_davis,    1),
            ("CSCI205",  cs_dept,   prof_smith,   ta_brown,    2),
            ("CSCI301",  cs_dept,   prof_lee,     ta_davis,    3),
            ("CSCI302",  cs_dept,   prof_smith,   ta_brown,    4),
            ("CSCI311",  cs_dept,   prof_lee,     ta_davis,    0),
            ("CSCI321",  cs_dept,   lect_noor,    ta_davis,    1),
            ("CSCI401",  cs_dept,   prof_smith,   ta_brown,    2),
            ("CSCI450",  cs_dept,   prof_lee,     ta_davis,    3),
            ("MATH111",  math_dept, prof_taylor,  ta_martinez, 4),
            ("MATH112",  math_dept, prof_taylor,  ta_martinez, 0),
            ("MATH211",  math_dept, prof_taylor,  ta_martinez, 1),
            ("MATH221",  math_dept, prof_taylor,  ta_martinez, 2),
            ("PHYS101C", phys_dept, prof_wilson,  ta_brown,    3),
            ("PHYS102",  phys_dept, prof_wilson,  ta_brown,    4),
            ("ENGR101",  engr_dept, prof_patel,   ta_davis,    0),
            ("ENGR201",  engr_dept, prof_patel,   ta_davis,    1),
            ("BIO101",   bio_dept,  prof_chen,    ta_brown,    2),
            ("BIO201",   bio_dept,  prof_chen,    ta_brown,    3),
            ("BUSI101",  busi_dept, prof_white,   ta_martinez, 4),
            ("BUSI201",  busi_dept, prof_white,   ta_martinez, 0),
            ("IT101",    it_dept,   prof_hassan,  ta_davis,    1),
            ("ENGL-102", lang_dept, prof_garcia,  ta_martinez, 2),
            ("SPAN-101", lang_dept, prof_garcia,  ta_martinez, 3),
        ]
        for code, dept, lec, ta, offset in s03_courses:
            add_course_sections(courses_map[code], s03, lec, ta, offset)

        # ── S04 sections (active) ─────────────────────────────────────────────
        s04_courses = [
            ("CSCI101",  cs_dept,   prof_smith,   ta_brown,    0),
            ("CSCI201",  cs_dept,   prof_lee,     ta_davis,    1),
            ("CSCI205",  cs_dept,   lect_noor,    ta_brown,    2),
            ("CSCI301",  cs_dept,   prof_lee,     ta_davis,    3),
            ("CSCI302",  cs_dept,   lect_noor,    ta_brown,    4),
            ("CSCI311",  cs_dept,   prof_smith,   ta_davis,    0),
            ("CSCI321",  cs_dept,   prof_lee,     ta_davis,    1),
            ("CSCI401",  cs_dept,   lect_noor,    ta_brown,    2),
            ("CSCI450",  cs_dept,   prof_smith,   ta_davis,    3),
            ("CSCI490",  cs_dept,   prof_lee,     ta_brown,    4),
            ("MATH111",  math_dept, prof_taylor,  ta_martinez, 0),
            ("MATH112",  math_dept, prof_taylor,  ta_martinez, 1),
            ("MATH211",  math_dept, prof_taylor,  ta_martinez, 2),
            ("MATH221",  math_dept, prof_taylor,  ta_martinez, 3),
            ("PHYS101C", phys_dept, prof_wilson,  ta_brown,    4),
            ("PHYS102",  phys_dept, prof_wilson,  ta_brown,    0),
            ("ENGR101",  engr_dept, prof_patel,   ta_davis,    1),
            ("ENGR201",  engr_dept, prof_patel,   ta_davis,    2),
            ("BIO101",   bio_dept,  prof_chen,    ta_brown,    3),
            ("BIO201",   bio_dept,  prof_chen,    ta_brown,    4),
            ("BUSI101",  busi_dept, prof_white,   ta_martinez, 0),
            ("BUSI201",  busi_dept, prof_white,   ta_martinez, 1),
            ("IT101",    it_dept,   prof_hassan,  ta_davis,    2),
            ("ENGL-102", lang_dept, prof_garcia,  ta_martinez, 3),
            ("SPAN-101", lang_dept, prof_garcia,  ta_martinez, 4),
        ]
        for code, dept, lec, ta, offset in s04_courses:
            add_course_sections(courses_map[code], s04, lec, ta, offset)

        for s in sections_to_add:
            db.add(s)
        await db.flush()

        # Build section lookup: (course_id, semester_id, type) → list[Section]
        all_secs = (await db.execute(select(Section))).scalars().all()
        sec_lookup: dict[tuple, list[Section]] = {}
        for s in all_secs:
            key = (s.course_id, s.semester_id, s.section_type)
            sec_lookup.setdefault(key, []).append(s)

        # ══════════════════════════════════════════════════════════════════════
        # 6.  STUDENTS  (30 new)
        # ══════════════════════════════════════════════════════════════════════
        first_names = ["Ahmed","Layla","Omar","Sara","Yusuf","Nora","Hassan","Dina",
                       "Khalid","Reem","Tariq","Hana","Faisal","Mona","Sami","Lina",
                       "Ziad","Aya","Kareem","Maya","Ali","Nadia","Tarek","Rania",
                       "Ibrahim","Salma","Walid","Heba","Jad","Farah"]
        last_names  = ["Al-Amin","Khalil","Mansour","Saleh","Farouq","Nasser","Zaki",
                       "Yousef","Ibrahim","Hassan","Omar","Saad","Haddad","Aziz","Qasem"]

        dept_pool = [cs_dept]*12 + [it_dept]*6 + [math_dept]*4 + \
                    [engr_dept]*3 + [bio_dept]*2 + [busi_dept]*2 + [phys_dept]*1
        random.shuffle(dept_pool)

        students: list[Student] = []
        for i, fname in enumerate(first_names):
            lname     = last_names[i % len(last_names)]
            dept      = dept_pool[i]
            class_yr  = random.choice([2022, 2023, 2024, 2025])
            stu = Student(
                enrollment_no=f"2024{10002 + i:05d}",
                first_name=fname, last_name=lname,
                class_year=class_yr,
                department_id=dept.id,
                enrollment_status="active",
            )
            db.add(stu)
            students.append(stu)
        await db.flush()

        # ══════════════════════════════════════════════════════════════════════
        # 7.  ENROLLMENTS
        # ══════════════════════════════════════════════════════════════════════
        grade_ts_s01 = datetime(2025, 1, 25, 12, 0, tzinfo=timezone.utc)
        grade_ts_s02 = datetime(2025, 6, 25, 12, 0, tzinfo=timezone.utc)
        grade_ts_s03 = datetime(2026, 1, 25, 12, 0, tzinfo=timezone.utc)

        def enroll(student, course_code, semester, grade, grade_ts=None, sec_num=1):
            """Create Enrollment + SectionEnrollments. Returns enrollment or None if dupe."""
            course = courses_map[course_code]
            status = grade_status(grade)
            enr = Enrollment(
                student_id=student.id, course_id=course.id, semester_id=semester.id,
                enrollment_date=semester.start_date, status=status,
                grade=grade if grade else None,
                grade_date=grade_ts if grade and grade not in ("I",) else None,
            )
            db.add(enr)
            return enr

        all_enrollments: list[tuple] = []  # (enrollment, course_code, semester_id, sec_num)

        def plan(student, course_code, semester, grade, grade_ts=None, sec_num=1):
            all_enrollments.append((student, course_code, semester, grade, grade_ts, sec_num))

        # ── CS students (12): S01/S02/S03 completed, S04 active ───────────────
        cs_students = [s for s in students if s.department_id == cs_dept.id]

        # Shared S01 foundation courses for CS students
        s01_cs_courses = [
            ("CSCI101", GOOD_GRADES),
            ("CSCI201", GOOD_GRADES),
            ("MATH111", MID_GRADES),
            ("ENGL-102", MID_GRADES),
        ]
        for stu in cs_students:
            for code, pool in s01_cs_courses:
                g = random.choice(pool)
                plan(stu, code, s01, g, grade_ts_s01)

        s02_cs_courses = [
            ("CSCI205", GOOD_GRADES),
            ("CSCI301", GOOD_GRADES),
            ("MATH112", MID_GRADES),
            ("SPAN-101", MID_GRADES + GOOD_GRADES),
        ]
        for stu in cs_students:
            for code, pool in s02_cs_courses:
                g = random.choice(pool)
                plan(stu, code, s02, g, grade_ts_s02)

        s03_cs_courses = [
            ("CSCI302", GOOD_GRADES),
            ("CSCI311", GOOD_GRADES),
            ("CSCI321", MID_GRADES + GOOD_GRADES),
            ("MATH211", MID_GRADES),
        ]
        for stu in cs_students:
            for code, pool in s03_cs_courses:
                g = random.choice(pool)
                plan(stu, code, s03, g, grade_ts_s03)

        # S04 active — no grades yet
        s04_cs_courses = ["CSCI401", "CSCI450", "MATH221", "PHYS101C"]
        for stu in cs_students:
            for code in s04_cs_courses:
                plan(stu, code, s04, None)

        # ── IT students (6) ────────────────────────────────────────────────────
        it_students = [s for s in students if s.department_id == it_dept.id]
        for stu in it_students:
            for code, pool in [("CSCI101", GOOD_GRADES), ("IT101", GOOD_GRADES),
                                ("ENGL-102", MID_GRADES), ("MATH111", MID_GRADES)]:
                plan(stu, code, s01, random.choice(pool), grade_ts_s01)
            for code, pool in [("CSCI201", GOOD_GRADES), ("CSCI301", MID_GRADES + GOOD_GRADES),
                                ("IT101", GOOD_GRADES), ("SPAN-101", MID_GRADES)]:
                plan(stu, code, s02, random.choice(pool), grade_ts_s02)
            for code in ["CSCI311", "IT101"]:
                plan(stu, code, s04, None)

        # ── MATH students (4) ─────────────────────────────────────────────────
        math_students = [s for s in students if s.department_id == math_dept.id]
        for stu in math_students:
            for code, pool in [("MATH111", GOOD_GRADES), ("PHYS101C", MID_GRADES),
                                ("ENGL-102", MID_GRADES), ("SPAN-101", MID_GRADES)]:
                plan(stu, code, s01, random.choice(pool), grade_ts_s01)
            for code, pool in [("MATH112", GOOD_GRADES), ("MATH211", GOOD_GRADES),
                                ("PHYS102", MID_GRADES)]:
                plan(stu, code, s02, random.choice(pool), grade_ts_s02)
            for code in ["MATH221", "PHYS102"]:
                plan(stu, code, s04, None)

        # ── ENGR students (3) ─────────────────────────────────────────────────
        engr_students = [s for s in students if s.department_id == engr_dept.id]
        for stu in engr_students:
            for code, pool in [("ENGR101", GOOD_GRADES), ("MATH111", GOOD_GRADES),
                                ("PHYS101C", MID_GRADES), ("ENGL-102", MID_GRADES)]:
                plan(stu, code, s01, random.choice(pool), grade_ts_s01)
            for code, pool in [("ENGR201", GOOD_GRADES), ("MATH112", MID_GRADES)]:
                plan(stu, code, s02, random.choice(pool), grade_ts_s02)
            for code in ["ENGR201", "PHYS102"]:
                plan(stu, code, s04, None)

        # ── BIO/BUSI students ─────────────────────────────────────────────────
        bio_busi = ([s for s in students if s.department_id == bio_dept.id] +
                    [s for s in students if s.department_id == busi_dept.id])
        for stu in bio_busi:
            dept_code = "BIO101" if stu.department_id == bio_dept.id else "BUSI101"
            dept_code2 = "BIO201" if stu.department_id == bio_dept.id else "BUSI201"
            for code, pool in [(dept_code, GOOD_GRADES), ("ENGL-102", MID_GRADES),
                                ("MATH111", MID_GRADES)]:
                plan(stu, code, s01, random.choice(pool), grade_ts_s01)
            plan(stu, dept_code2, s02, random.choice(MID_GRADES + GOOD_GRADES), grade_ts_s02)
            plan(stu, dept_code, s04, None)

        # ── PHYS student ──────────────────────────────────────────────────────
        phys_students = [s for s in students if s.department_id == phys_dept.id]
        for stu in phys_students:
            plan(stu, "PHYS101C", s01, random.choice(GOOD_GRADES), grade_ts_s01)
            plan(stu, "MATH111",  s01, random.choice(MID_GRADES),  grade_ts_s01)
            plan(stu, "PHYS102",  s02, random.choice(MID_GRADES),  grade_ts_s02)
            plan(stu, "PHYS102",  s04, None)

        # ── A few dropped/withdrawn/failed enrollments for variety ────────────
        sample_cs = cs_students[:3]
        for stu in sample_cs:
            plan(stu, "CSCI479", s02, "W", grade_ts_s02)   # withdrawn
        plan(cs_students[0], "CSCI479", s03, "F", grade_ts_s03)  # failed, retook
        plan(cs_students[1], "CSCI479", s03, "B", grade_ts_s03)  # passed on retry

        # ── Flush all enrollments then attach sections ────────────────────────
        enrolled_set: set[tuple] = set()  # (student_id, course_id, semester_id)
        enr_objs: list[tuple] = []        # (enrollment, course_code, semester_id)

        for student, course_code, semester, grade, grade_ts, sec_num in all_enrollments:
            key = (student.id, courses_map[course_code].id, semester.id)
            if key in enrolled_set:
                continue
            enrolled_set.add(key)

            status = grade_status(grade)
            enr = Enrollment(
                student_id=student.id,
                course_id=courses_map[course_code].id,
                semester_id=semester.id,
                enrollment_date=semester.start_date,
                status=status,
                grade=grade if grade else None,
                grade_date=grade_ts if (grade and grade not in ("I",)) else None,
            )
            db.add(enr)
            enr_objs.append((enr, course_code, semester.id, sec_num))

        await db.flush()

        # Attach section enrollments
        for enr, course_code, semester_id, sec_num in enr_objs:
            course = courses_map[course_code]
            for sec_type in ("lecture", "tutorial", "lab"):
                if not getattr(course, f"has_{sec_type}"):
                    continue
                secs = sec_lookup.get((course.id, semester_id, sec_type), [])
                if not secs:
                    continue
                # pick section with matching sec_num, fall back to first
                target = next((s for s in secs if s.section_number == sec_num), secs[0])
                db.add(SectionEnrollment(enrollment_id=enr.id, section_id=target.id))

        await db.commit()

        # ══════════════════════════════════════════════════════════════════════
        # 8.  SUMMARY
        # ══════════════════════════════════════════════════════════════════════
        from sqlalchemy import func
        for model in (Department, Semester, Instructor, Course, Section, Student, Enrollment):
            n = (await db.execute(select(func.count()).select_from(model))).scalar_one()
            print(f"  {model.__tablename__:<30} {n:>4}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
    print("\nBulk seed complete.")
