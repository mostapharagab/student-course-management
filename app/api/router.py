from fastapi import APIRouter

from app.api.v1 import courses, departments, enrollments, instructors, sections, semesters, students

router = APIRouter(prefix="/api/v1")

router.include_router(departments.router)
router.include_router(semesters.router)
router.include_router(instructors.router)
router.include_router(students.router)
router.include_router(courses.router)
router.include_router(sections.router)
router.include_router(enrollments.router)
