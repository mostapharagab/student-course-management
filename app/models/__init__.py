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

__all__ = [
    "Course",
    "CourseAllowedDepartment",
    "CoursePrerequisite",
    "Department",
    "Enrollment",
    "Instructor",
    "Section",
    "SectionEnrollment",
    "Semester",
    "Student",
]
