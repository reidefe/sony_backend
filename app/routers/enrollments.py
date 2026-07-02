from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.course import Course, Quiz
from app.models.enrollment import Enrollment, LessonProgress
from app.models.certificate import Certificate
from app.schemas.enrollment import EnrollmentOut
from app.schemas.course import QuizSubmit, QuizResult
from app.core.deps import get_current_user
from app.models.user import User
from app.services.certificate_service import issue_certificate

router = APIRouter(prefix="/enrollments", tags=["enrollments"])


@router.get("/me", response_model=List[EnrollmentOut])
def my_enrollments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Enrollment)
        .options(joinedload(Enrollment.course))
        .filter(Enrollment.user_id == current_user.id)
        .all()
    )


@router.post("/{course_id}", response_model=EnrollmentOut, status_code=201)
def enroll(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = db.query(Course).filter(Course.id == course_id, Course.is_published == True).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    existing = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id, Enrollment.course_id == course_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled")

    if not course.is_free and course.price > 0:
        raise HTTPException(status_code=402, detail="Payment required to enroll")

    enrollment = Enrollment(user_id=current_user.id, course_id=course_id)
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment


@router.post("/{course_id}/lessons/{lesson_id}/complete", status_code=204)
def complete_lesson(
    course_id: int,
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id, Enrollment.course_id == course_id
    ).first()
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled")

    existing = db.query(LessonProgress).filter(
        LessonProgress.enrollment_id == enrollment.id, LessonProgress.lesson_id == lesson_id
    ).first()
    if not existing:
        db.add(LessonProgress(enrollment_id=enrollment.id, lesson_id=lesson_id))
        db.commit()

    # Recalculate progress
    from app.models.course import Lesson
    total = db.query(Lesson).filter(Lesson.course_id == course_id).count()
    completed = db.query(LessonProgress).filter(LessonProgress.enrollment_id == enrollment.id).count()
    enrollment.progress_percent = (completed / total * 100) if total else 0
    db.commit()


@router.post("/{course_id}/quiz/submit", response_model=QuizResult)
def submit_quiz(
    course_id: int,
    body: QuizSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id, Enrollment.course_id == course_id
    ).first()
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled")

    quiz = (
        db.query(Quiz)
        .options(joinedload(Quiz.questions))
        .filter(Quiz.course_id == course_id)
        .first()
    )
    if not quiz:
        raise HTTPException(status_code=404, detail="No quiz for this course")

    questions = quiz.questions
    if len(body.answers) != len(questions):
        raise HTTPException(status_code=400, detail="Answer count mismatch")

    correct = sum(
        1 for q, a in zip(questions, body.answers) if q.correct_answer == a
    )
    score = (correct / len(questions) * 100) if questions else 0
    passed = score >= quiz.passing_score

    enrollment.quiz_score = score
    if passed and not enrollment.is_completed:
        enrollment.is_completed = True
        enrollment.completed_at = datetime.utcnow()
        enrollment.progress_percent = 100.0

        # Issue certificate if not already issued
        existing_cert = db.query(Certificate).filter(
            Certificate.user_id == current_user.id, Certificate.course_id == course_id
        ).first()
        if not existing_cert:
            course = db.query(Course).filter(Course.id == course_id).first()
            cert_number, file_url = issue_certificate(
                current_user.id, current_user.full_name, course_id, course.title, score
            )
            cert = Certificate(
                user_id=current_user.id,
                course_id=course_id,
                certificate_number=cert_number,
                file_url=file_url,
            )
            db.add(cert)
    db.commit()

    return QuizResult(
        score=score,
        passed=passed,
        passing_score=quiz.passing_score,
        correct_count=correct,
        total_questions=len(questions),
    )
