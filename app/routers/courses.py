from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.course import Course, Lesson, Quiz, Question
from app.models.enrollment import Enrollment
from app.schemas.course import CourseOut, CourseDetail, LessonOut, QuizOut, QuestionOut
from app.core.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=List[CourseOut])
def list_courses(
    category: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Course).filter(Course.is_published == True)
    if category:
        q = q.filter(Course.category == category)
    if level:
        q = q.filter(Course.level == level)
    return q.order_by(Course.created_at.desc()).all()


@router.get("/{course_id}", response_model=CourseDetail)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    course = (
        db.query(Course)
        .options(joinedload(Course.lessons), joinedload(Course.quizzes).joinedload(Quiz.questions))
        .filter(Course.id == course_id, Course.is_published == True)
        .first()
    )
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Check if user is enrolled to reveal all lessons
    enrolled = False
    if current_user:
        enrolled = db.query(Enrollment).filter(
            Enrollment.user_id == current_user.id,
            Enrollment.course_id == course_id
        ).first() is not None

    detail = CourseDetail.from_orm(course)
    # Hide video URLs for non-enrolled, non-preview lessons
    if not enrolled:
        for lesson in detail.lessons:
            if not lesson.is_preview:
                lesson.video_url = None
                lesson.file_url = None
        detail.quizzes = []
    return detail


@router.get("/{course_id}/lessons", response_model=List[LessonOut])
def get_lessons(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.course_id == course_id
    ).first()
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")
    lessons = db.query(Lesson).filter(Lesson.course_id == course_id).order_by(Lesson.order).all()
    return lessons
