"""
Seed script: Mostafa Ragab — Session 01
Run: python seed_session01.py
"""
import asyncio
from datetime import date, time, datetime, timezone

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.models.course import Course
from app.models.course_allowed_department import CourseAllowedDepartment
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


async def seed() -> None:
    async with AsyncSession() as db:

        # ── Departments ───────────────────────────────────────────────────────
        cs_dept = Department(name="Computer Science", code="CS")
        arts_dept = Department(name="Arts", code="ARTS")
        db.add(cs_dept)
        db.add(arts_dept)
        await db.flush()

        # ── Semester ──────────────────────────────────────────────────────────
        semester = Semester(
            name="Session 01",
            year=2024,
            start_date=date(2024, 9, 1),
            end_date=date(2025, 1, 20),
            is_active=True,
        )
        db.add(semester)
        await db.flush()

        # ── Instructors ───────────────────────────────────────────────────────
        prof_smith = Instructor(
            first_name="John", last_name="Smith",
            hire_date=date(2010, 8, 1),
            employment_type="full_time", rank="professor",
            department_id=cs_dept.id,
        )
        prof_jones = Instructor(
            first_name="Alice", last_name="Jones",
            hire_date=date(2015, 8, 1),
            employment_type="full_time", rank="assistant_professor",
            department_id=arts_dept.id,
        )
        ta_brown = Instructor(
            first_name="Mark", last_name="Brown",
            hire_date=date(2022, 9, 1),
            employment_type="part_time", rank="teaching_assistant",
            department_id=cs_dept.id,
        )
        db.add_all([prof_smith, prof_jones, ta_brown])
        await db.flush()

        # ── Courses ───────────────────────────────────────────────────────────
        # ARTS105 default credits = 3; CS department gets credits_override = 2
        arts105 = Course(
            code="ARTS105", name="Music Appreciation",
            credits=3, has_lecture=True, has_tutorial=False, has_lab=False,
        )
        csci101 = Course(
            code="CSCI101", name="Computer & Information Skills",
            credits=3, has_lecture=True, has_tutorial=True, has_lab=True,
        )
        csci201 = Course(
            code="CSCI201", name="Introduction to Programming",
            credits=3, has_lecture=True, has_tutorial=True, has_lab=True,
        )
        db.add_all([arts105, csci101, csci201])
        await db.flush()

        # Allow courses for CS students; ARTS105 carries a 2-credit override for CS
        db.add(CourseAllowedDepartment(course_id=arts105.id, department_id=cs_dept.id, credits_override=2))
        db.add(CourseAllowedDepartment(course_id=csci101.id, department_id=cs_dept.id))
        db.add(CourseAllowedDepartment(course_id=csci201.id, department_id=cs_dept.id))
        # CSCI101 also available in the Arts department (general-education)
        db.add(CourseAllowedDepartment(course_id=arts105.id, department_id=arts_dept.id))
        await db.flush()

        # NOTE: CSCI101 and CSCI201 are taken concurrently — no prerequisite row added.

        # ── Sections ─────────────────────────────────────────────────────────
        # ARTS105 — Lecture 02
        arts105_lec02 = Section(
            course_id=arts105.id, semester_id=semester.id, instructor_id=prof_jones.id,
            section_number=2, section_code="ARTS105-LEC-02", section_type="lecture",
            day_of_week="monday", start_time=time(8, 0), end_time=time(9, 30),
            capacity=40,
        )

        # CSCI101 — Lecture 09 / Tutorial 09 / Lab 09  (cohort = section_number 9)
        csci101_lec09 = Section(
            course_id=csci101.id, semester_id=semester.id, instructor_id=prof_smith.id,
            section_number=9, section_code="CSCI101-LEC-09", section_type="lecture",
            day_of_week="sunday", start_time=time(10, 0), end_time=time(11, 30),
            capacity=40,
        )
        csci101_tut09 = Section(
            course_id=csci101.id, semester_id=semester.id, instructor_id=ta_brown.id,
            section_number=9, section_code="CSCI101-TUT-09", section_type="tutorial",
            day_of_week="tuesday", start_time=time(10, 0), end_time=time(11, 0),
            capacity=25,
        )
        csci101_lab09 = Section(
            course_id=csci101.id, semester_id=semester.id, instructor_id=ta_brown.id,
            section_number=9, section_code="CSCI101-LAB-09", section_type="lab",
            day_of_week="thursday", start_time=time(10, 0), end_time=time(12, 0),
            capacity=20,
        )

        # CSCI201 — Lecture 05 / Tutorial 05 / Lab 05  (cohort = section_number 5)
        csci201_lec05 = Section(
            course_id=csci201.id, semester_id=semester.id, instructor_id=prof_smith.id,
            section_number=5, section_code="CSCI201-LEC-05", section_type="lecture",
            day_of_week="monday", start_time=time(11, 30), end_time=time(13, 0),
            capacity=40,
        )
        csci201_tut05 = Section(
            course_id=csci201.id, semester_id=semester.id, instructor_id=ta_brown.id,
            section_number=5, section_code="CSCI201-TUT-05", section_type="tutorial",
            day_of_week="wednesday", start_time=time(10, 0), end_time=time(11, 0),
            capacity=25,
        )
        csci201_lab05 = Section(
            course_id=csci201.id, semester_id=semester.id, instructor_id=ta_brown.id,
            section_number=5, section_code="CSCI201-LAB-05", section_type="lab",
            day_of_week="wednesday", start_time=time(11, 0), end_time=time(13, 0),
            capacity=20,
        )

        db.add_all([
            arts105_lec02,
            csci101_lec09, csci101_tut09, csci101_lab09,
            csci201_lec05, csci201_tut05, csci201_lab05,
        ])
        await db.flush()

        # ── Student ───────────────────────────────────────────────────────────
        student = Student(
            enrollment_no="202400001",
            first_name="Mostafa",
            last_name="Ragab",
            class_year=2024,
            department_id=cs_dept.id,
            enrollment_status="active",
        )
        db.add(student)
        await db.flush()

        # ── Enrollments ───────────────────────────────────────────────────────
        # Use credits_override for ARTS105 in credit accounting
        grade_ts = datetime(2025, 1, 25, 12, 0, 0, tzinfo=timezone.utc)

        def make_enrollment(course_id: int, grade: str) -> Enrollment:
            if grade == "W":
                status = "withdrawn"
            elif grade == "I":
                status = "active"
            elif grade == "F":
                status = "failed"
            else:
                status = "completed"
            return Enrollment(
                student_id=student.id,
                course_id=course_id,
                semester_id=semester.id,
                enrollment_date=date(2024, 9, 1),
                status=status,
                grade=grade,
                grade_date=grade_ts,
            )

        enr_arts105 = make_enrollment(arts105.id, "A+")
        enr_csci101 = make_enrollment(csci101.id, "A+")
        enr_csci201 = make_enrollment(csci201.id, "A")
        db.add_all([enr_arts105, enr_csci101, enr_csci201])
        await db.flush()

        # ── Section enrollments ───────────────────────────────────────────────
        for enr, sections in [
            (enr_arts105, [arts105_lec02]),
            (enr_csci101, [csci101_lec09, csci101_tut09, csci101_lab09]),
            (enr_csci201, [csci201_lec05, csci201_tut05, csci201_lab05]),
        ]:
            for sec in sections:
                db.add(SectionEnrollment(enrollment_id=enr.id, section_id=sec.id))

        await db.commit()

        # ── GPA report ────────────────────────────────────────────────────────
        # Recompute using credits_override where applicable:
        # ARTS105 → 2 cr (override), CSCI101 → 3 cr, CSCI201 → 3 cr  = 8 effective credits
        transcript = await get_transcript(db, student.id)

    # ── Print results ─────────────────────────────────────────────────────────
    GRADE_POINTS = {
        "A+": 4.0, "A": 4.0, "A-": 3.7,
        "B+": 3.3, "B": 3.0, "B-": 2.7,
        "C+": 2.3, "C": 2.0, "C-": 1.7,
        "D+": 1.3, "D": 1.0, "D-": 0.7,
        "F":  0.0,
    }

    print("\n" + "═" * 68)
    print("  Mostafa Ragab  |  202400001  |  Computer Science  |  Session 01")
    print("═" * 68)
    # Credits to use per course (accounting for override)
    credit_map = {
        "ARTS105": 2,   # credits_override for CS
        "CSCI101": 3,
        "CSCI201": 3,
    }
    sem = transcript["semesters"][0]
    total_cr = 0
    total_pts = 0.0
    print(f"\n  {'Course':<10} {'Name':<42} {'Cr':>2}  {'Grade':<5}  {'Points'}")
    print(f"  {'─'*10} {'─'*42} {'──':>2}  {'─'*5}  {'──────'}")
    for c in sem["courses"]:
        cr = credit_map.get(c["course_code"], c["credits"])
        grade = c["grade"] or "—"
        pts = GRADE_POINTS.get(grade, None)
        pts_str = f"{pts * cr:.2f}" if pts is not None else "—"
        if pts is not None:
            total_cr += cr
            total_pts += pts * cr
        print(f"  {c['course_code']:<10} {c['course_name']:<42} {cr:>2}   {grade:<5}  {pts_str}")

    gpa = round(total_pts / total_cr, 2) if total_cr else 0.0
    print(f"\n  Session Credits : {total_cr}")
    print(f"  Quality Points  : {total_pts:.2f}")
    print(f"  Session GPA     : {gpa:.2f}")
    print(f"  Cumulative GPA  : {transcript['cumulative_gpa']:.2f}")
    print("═" * 68 + "\n")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
