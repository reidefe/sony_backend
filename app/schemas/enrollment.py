from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.schemas.course import CourseOut


class EnrollmentOut(BaseModel):
    id: int
    course_id: int
    enrolled_at: datetime
    completed_at: Optional[datetime]
    progress_percent: float
    is_completed: bool
    quiz_score: Optional[float]
    course: CourseOut

    class Config:
        from_attributes = True


class LessonProgressOut(BaseModel):
    lesson_id: int
    completed_at: datetime

    class Config:
        from_attributes = True
