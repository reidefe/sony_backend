from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class LessonOut(BaseModel):
    id: int
    title: str
    content: Optional[str]
    video_url: Optional[str]
    file_url: Optional[str]
    order: int
    duration_minutes: int
    is_preview: bool

    class Config:
        from_attributes = True


class QuestionOut(BaseModel):
    id: int
    text: str
    options: List[str]

    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, obj):
        return cls(id=obj.id, text=obj.text, options=obj.options)


class QuizOut(BaseModel):
    id: int
    title: str
    passing_score: int
    questions: List[QuestionOut]

    class Config:
        from_attributes = True


class CourseOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    short_description: Optional[str]
    price: float
    thumbnail_url: Optional[str]
    preview_video_url: Optional[str]
    category: Optional[str]
    level: str
    duration_hours: float
    is_published: bool
    is_free: bool
    passing_score: int
    created_at: datetime

    class Config:
        from_attributes = True


class CourseDetail(CourseOut):
    lessons: List[LessonOut] = []
    quizzes: List[QuizOut] = []


class QuizSubmit(BaseModel):
    answers: List[int]  # list of chosen option indexes


class QuizResult(BaseModel):
    score: float
    passed: bool
    passing_score: int
    correct_count: int
    total_questions: int
