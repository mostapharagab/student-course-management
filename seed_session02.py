"""
Seed script: Mostafa Ragab — Session 02
Assumes seed_session01.py has already been run.
Run: python seed_session02.py
"""
import asyncio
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
from app.services.gpa import get_transcript

settings = get_settings()
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSession = async_sessionmaker(engine, expire_on_commit=False)

GRADE_POINTS: dict[str, float] = {
    "A+": 4.0, "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0, "D-": 0.7,
    "F":  0.0,
}


async def seed() -> None:
    async with AsyncSession() as db:

        # ── Fetch existing entities from Session 01 ───────────────────────────
        cs_dept    = (await db.execute(select(Department).where(Department.code == "CS"))).scalar_one()
        csci101    = (await db.execute(select(Course).where(Course.code == "CSCI101"))).scalar_one()
        csci201    = (await db.execute(select(Course).where(Course.code == "CSCI201"))).scalar_one()
        student    = (await db.execute(select(Student).where(Student.enrollment_no == "202400001"))).scalar_one()
        prof_smith = (await db.execute(select(Instructor).where(Instructor.last_name == "Smith"))).scalar_one()

        # ── New departments ───────────────────────────────────────────────────
        math_dept = Department(name="Mathematics", code="MATH")
        phys_dept = Department(name="Physics",     code="PHYS")
        lang_dept = Department(name="Languages",   code="LANG")
        db.add_all([math_dept, phys_dept, lang_dept])
        await db.flush()

        # ── New instructors ───────────────────────────────────────────────────
        prof_taylor = Instructor(
            first_name="Sarah", last_name="Taylor",
            hire_date=date(2008, 8, 1),
            employment_type="full_time", rank="associate_professor",
            department_id=math_dept.id,
        )
        prof_wilson = Instructor(
            first_name="James", last_name="Wilson",
            hire_date=date(2012, 8, 1),
            employment_type="full_time", rank="professor",
            department_id=phys_dept.id,
        )
        prof_garcia = Instructor(
            first_name="Maria", last_name="Garcia",
            hire_date=date(2018, 8, 1),
            employment_type="full_time", rank="assistant_professor",
            department_id=lang_dept.id,
        )
        db.add_all([prof_taylor, prof_wilson, prof_garcia])
        await db.flush()

        # ── Semester 02 ───────────────────────────────────────────────────────
        semester = Semester(
            name="Session 02",
            year=2025,
            start_date=date(2025, 2, 1),
            end_date=date(2025, 6, 20),
            is_active=True,
        )
        db.add(semester)
        await db.flush()

        # ── New courses ───────────────────────────────────────────────────────
        csci205  = Course(code="CSCI205",   name="Introduction to Computer Systems",       credits=3, has_lecture=True)
        csci479  = Course(code="CSCI479",   name="Selected Topics in Computer Science",    credits=3, has_lecture=True)
        engl102  = Course(code="ENGL-102",  name="English II",                             credits=3, has_lecture=True)
        math111  = Course(code="MATH111",   name="Analytical Geometry & Calculus I",       credits=4, has_lecture=True)
        phys101c = Course(code="PHYS101C",  name="Physics I",                              credits=4, has_lecture=True)
        span101  = Course(code="SPAN-101",  name="Introduction to Spanish Language",       credits=3, has_lecture=True)
        db.add_all([csci205, csci479, engl102, math111, phys101c, span101])
        await db.flush()

        # ── Prerequisites ─────────────────────────────────────────────────────
        db.add(CoursePrerequisite(course_id=csci205.id, prerequisite_id=csci101.id))  # CSCI205 → CSCI101
        db.add(CoursePrerequisite(course_id=csci479.id, prerequisite_id=csci201.id))  # CSCI479 → CSCI201
        await db.flush()

        # ── Allow courses for CS students ─────────────────────────────────────
        for course in (csci205, csci479, engl102, math111, phys101c, span101):
            db.add(CourseAllowedDepartment(course_id=course.id, department_id=cs_dept.id))
        # Home-department entries
        db.add(CourseAllowedDepartment(course_id=engl102.id,  department_id=lang_dept.id))
        db.add(CourseAllowedDepartment(course_id=math111.id,  department_id=math_dept.id))
        db.add(CourseAllowedDepartment(course_id=phys101c.id, department_id=phys_dept.id))
        db.add(CourseAllowedDepartment(course_id=span101.id,  department_id=lang_dept.id))
        await db.flush()

        # ── Sections ─────────────────────────────────────────────────────────
        csci205_lec01  = Section(course_id=csci205.id,  semester_id=semester.id, instructor_id=prof_smith.id,
                                 section_number=1, section_code="CSCI205-LEC-01",  section_type="lecture",
                                 day_of_week="sunday",    start_time=time(8,  0), end_time=time(9, 30),  capacity=40)
        csci479_lec03  = Section(course_id=csci479.id,  semester_id=semester.id, instructor_id=prof_smith.id,
                                 section_number=3, section_code="CSCI479-LEC-03",  section_type="lecture",
                                 day_of_week="monday",    start_time=time(8,  0), end_time=time(9, 30),  capacity=35)
        engl102_lec01  = Section(course_id=engl102.id,  semester_id=semester.id, instructor_id=prof_garcia.id,
                                 section_number=1, section_code="ENGL-102-LEC-01", section_type="lecture",
                                 day_of_week="tuesday",   start_time=time(8,  0), end_time=time(9, 30),  capacity=30)
        math111_lec03  = Section(course_id=math111.id,  semester_id=semester.id, instructor_id=prof_taylor.id,
                                 section_number=3, section_code="MATH111-LEC-03",  section_type="lecture",
                                 day_of_week="sunday",    start_time=time(10, 0), end_time=time(11,30),  capacity=40)
        phys101c_lec03 = Section(course_id=phys101c.id, semester_id=semester.id, instructor_id=prof_wilson.id,
                                 section_number=3, section_code="PHYS101C-LEC-03", section_type="lecture",
                                 day_of_week="wednesday", start_time=time(8,  0), end_time=time(9, 30),  capacity=40)
        span101_lec02  = Section(course_id=span101.id,  semester_id=semester.id, instructor_id=prof_garcia.id,
                                 section_number=2, section_code="SPAN-101-LEC-02", section_type="lecture",
                                 day_of_week="thursday",  start_time=time(8,  0), end_time=time(9, 30),  capacity=25)
        db.add_all([csci205_lec01, csci479_lec03, engl102_lec01,
                    math111_lec03, phys101c_lec03, span101_lec02])
        await db.flush()

        # ── Enrollments ───────────────────────────────────────────────────────
        grade_ts = datetime(2025, 6, 25, 12, 0, 0, tzinfo=timezone.utc)

        def make_enrollment(course_id: int, grade: str) -> Enrollment:
            status = "withdrawn" if grade == "W" else ("active" if grade == "I" else ("failed" if grade == "F" else "completed"))
            return Enrollment(
                student_id=student.id, course_id=course_id,
                semester_id=semester.id, enrollment_date=date(2025, 2, 1),
                status=status, grade=grade, grade_date=grade_ts,
            )

        enr_csci205  = make_enrollment(csci205.id,  "A")
        enr_csci479  = make_enrollment(csci479.id,  "A")
        enr_engl102  = make_enrollment(engl102.id,  "C")
        enr_math111  = make_enrollment(math111.id,  "B")
        enr_phys101c = make_enrollment(phys101c.id, "B")
        enr_span101  = make_enrollment(span101.id,  "A")
        db.add_all([enr_csci205, enr_csci479, enr_engl102,
                    enr_math111, enr_phys101c, enr_span101])
        await db.flush()

        # ── Section enrollments ───────────────────────────────────────────────
        for enr, sec in [
            (enr_csci205,  csci205_lec01),
            (enr_csci479,  csci479_lec03),
            (enr_engl102,  engl102_lec01),
            (enr_math111,  math111_lec03),
            (enr_phys101c, phys101c_lec03),
            (enr_span101,  span101_lec02),
        ]:
            db.add(SectionEnrollment(enrollment_id=enr.id, section_id=sec.id))

        await db.commit()

        transcript = await get_transcript(db, student.id)

    # ── Print full transcript ─────────────────────────────────────────────────
    credit_overrides = {"ARTS105": 2}   # CS department credits_override from S01

    print("\n" + "═" * 72)
    print(f"  Transcript — Mostafa Ragab (202400001) — Computer Science")
    print("═" * 72)

    cum_pts = 0.0
    cum_cr  = 0

    for sem in transcript["semesters"]:
        bar = "─" * (54 - len(sem["semester_name"]))
        print(f"\n  ┌─ {sem['semester_name']} {bar}")
        print(f"  │  {'Course':<12} {'Name':<38} {'Cr':>2}  {'Grade':<4}  {'Pts'}")
        print(f"  │  {'─'*12} {'─'*38} {'──':>2}  {'─'*4}  {'─'*5}")
        s_pts = 0.0
        s_cr  = 0
        for c in sem["courses"]:
            cr    = credit_overrides.get(c["course_code"], c["credits"])
            grade = c["grade"] or "—"
            pts   = GRADE_POINTS.get(grade)
            pts_s = f"{pts * cr:5.2f}" if pts is not None else "  —  "
            if pts is not None:
                s_cr  += cr
                s_pts += pts * cr
            print(f"  │  {c['course_code']:<12} {c['course_name']:<38} {cr:>2}   {grade:<4}  {pts_s}")
        sgpa = round(s_pts / s_cr, 2) if s_cr else 0.0
        print(f"  │")
        print(f"  │  Credits: {s_cr}   Quality Points: {s_pts:.2f}   GPA: {sgpa:.2f}")
        print(f"  └{'─'*62}")
        cum_pts += s_pts
        cum_cr  += s_cr

    cgpa = round(cum_pts / cum_cr, 2) if cum_cr else 0.0
    print(f"\n  Cumulative Credits : {cum_cr}")
    print(f"  Cumulative Points  : {cum_pts:.2f}")
    print(f"  Cumulative GPA     : {cgpa:.2f}")
    print("═" * 72 + "\n")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
