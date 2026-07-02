"""Admin-only REST endpoints for course and media management.
These complement the SQLAdmin UI — useful for programmatic access or a custom admin frontend.
"""
import json
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.course import Course, Lesson, Quiz, Question
from app.schemas.course import CourseDetail, LessonOut
from app.core.deps import get_admin_user
from app.models.user import User
from app.services.storage_service import save_thumbnail, save_lesson_video, save_lesson_file, delete_file

router = APIRouter(prefix="/admin/courses", tags=["admin"])


@router.post("", response_model=CourseDetail, status_code=201)
async def create_course(
    title: str = Form(...),
    description: str = Form(""),
    short_description: str = Form(""),
    price: float = Form(0.0),
    category: str = Form(""),
    level: str = Form("beginner"),
    duration_hours: float = Form(0),
    is_published: bool = Form(False),
    is_free: bool = Form(False),
    passing_score: int = Form(70),
    certificate_template: str = Form("default"),
    thumbnail: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    thumbnail_url = None
    if thumbnail and thumbnail.filename:
        thumbnail_url = await save_thumbnail(thumbnail)

    course = Course(
        title=title,
        description=description,
        short_description=short_description,
        price=price,
        category=category,
        level=level,
        duration_hours=duration_hours,
        is_published=is_published,
        is_free=is_free,
        passing_score=passing_score,
        certificate_template=certificate_template,
        thumbnail_url=thumbnail_url,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.patch("/{course_id}", response_model=CourseDetail)
async def update_course(
    course_id: int,
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    short_description: Optional[str] = Form(None),
    price: Optional[float] = Form(None),
    category: Optional[str] = Form(None),
    level: Optional[str] = Form(None),
    duration_hours: Optional[float] = Form(None),
    is_published: Optional[bool] = Form(None),
    is_free: Optional[bool] = Form(None),
    passing_score: Optional[int] = Form(None),
    certificate_template: Optional[str] = Form(None),
    thumbnail: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if thumbnail and thumbnail.filename:
        if course.thumbnail_url:
            delete_file(course.thumbnail_url)
        course.thumbnail_url = await save_thumbnail(thumbnail)

    updates = {
        "title": title, "description": description, "short_description": short_description,
        "price": price, "category": category, "level": level, "duration_hours": duration_hours,
        "is_published": is_published, "is_free": is_free, "passing_score": passing_score,
        "certificate_template": certificate_template,
    }
    for field, value in updates.items():
        if value is not None:
            setattr(course, field, value)

    db.commit()
    db.refresh(course)
    return course


@router.delete("/{course_id}", status_code=204)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.thumbnail_url:
        delete_file(course.thumbnail_url)
    db.delete(course)
    db.commit()


@router.post("/{course_id}/lessons", response_model=LessonOut, status_code=201)
async def add_lesson(
    course_id: int,
    title: str = Form(...),
    content: str = Form(""),
    order: int = Form(0),
    duration_minutes: int = Form(0),
    is_preview: bool = Form(False),
    video: Optional[UploadFile] = File(None),
    attachment: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    if not db.query(Course).filter(Course.id == course_id).first():
        raise HTTPException(status_code=404, detail="Course not found")

    video_url = None
    if video and video.filename:
        video_url = await save_lesson_video(video)

    file_url = None
    if attachment and attachment.filename:
        file_url = await save_lesson_file(attachment)

    lesson = Lesson(
        course_id=course_id,
        title=title,
        content=content,
        order=order,
        duration_minutes=duration_minutes,
        is_preview=is_preview,
        video_url=video_url,
        file_url=file_url,
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/{course_id}/lessons/{lesson_id}", status_code=204)
def delete_lesson(
    course_id: int,
    lesson_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id, Lesson.course_id == course_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    if lesson.video_url:
        delete_file(lesson.video_url)
    if lesson.file_url:
        delete_file(lesson.file_url)
    db.delete(lesson)
    db.commit()


@router.post("/{course_id}/quiz", status_code=201)
def create_quiz(
    course_id: int,
    title: str = Form(...),
    passing_score: int = Form(70),
    questions_json: str = Form(..., description='JSON array: [{"text":"Q?","options":["A","B","C","D"],"correct_answer":0}]'),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    if not db.query(Course).filter(Course.id == course_id).first():
        raise HTTPException(status_code=404, detail="Course not found")

    try:
        questions_data = json.loads(questions_json)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in questions_json")

    quiz = Quiz(course_id=course_id, title=title, passing_score=passing_score)
    db.add(quiz)
    db.flush()

    for q in questions_data:
        question = Question(
            quiz_id=quiz.id,
            text=q["text"],
            options_json=json.dumps(q["options"]),
            correct_answer=q["correct_answer"],
        )
        db.add(question)

    db.commit()
    db.refresh(quiz)
    return {"id": quiz.id, "title": quiz.title, "question_count": len(questions_data)}
