import json
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    short_description = Column(String(500))
    price = Column(Float, nullable=False, default=0.0)
    thumbnail_url = Column(String)
    preview_video_url = Column(String)
    category = Column(String, index=True)
    level = Column(String, default="beginner")  # beginner | intermediate | advanced
    duration_hours = Column(Float, default=0)
    is_published = Column(Boolean, default=False)
    is_free = Column(Boolean, default=False)
    passing_score = Column(Integer, default=70)
    certificate_template = Column(String, default="default")  # template name for cert
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lessons = relationship("Lesson", back_populates="course", order_by="Lesson.order", cascade="all, delete-orphan")
    enrollments = relationship("Enrollment", back_populates="course")
    payments = relationship("Payment", back_populates="course")
    certificates = relationship("Certificate", back_populates="course")
    quizzes = relationship("Quiz", back_populates="course", cascade="all, delete-orphan")

    def __str__(self):
        return self.title


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text)
    video_url = Column(String)
    file_url = Column(String)
    order = Column(Integer, default=0)
    duration_minutes = Column(Integer, default=0)
    is_preview = Column(Boolean, default=False)  # free preview without enrollment
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    course = relationship("Course", back_populates="lessons")
    progress = relationship("LessonProgress", back_populates="lesson", cascade="all, delete-orphan")

    def __str__(self):
        return self.title


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    passing_score = Column(Integer, default=70)

    course = relationship("Course", back_populates="quizzes")
    questions = relationship("Question", back_populates="quiz", cascade="all, delete-orphan")

    def __str__(self):
        return self.title


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    options_json = Column(Text)  # JSON array of option strings
    correct_answer = Column(Integer)  # 0-based index of correct option

    quiz = relationship("Quiz", back_populates="questions")

    @property
    def options(self):
        return json.loads(self.options_json) if self.options_json else []

    @options.setter
    def options(self, value):
        self.options_json = json.dumps(value)
