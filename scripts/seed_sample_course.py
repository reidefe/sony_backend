"""Seed a sample course with lessons and a quiz for development.

Usage:
    python -m scripts.seed_sample_course
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import *  # noqa
from app.models.course import Course, Lesson, Quiz, Question

Base.metadata.create_all(bind=engine)
db = SessionLocal()

course = Course(
    title="Python for Beginners",
    description="A comprehensive introduction to Python programming from zero.",
    short_description="Learn Python from scratch in this beginner-friendly course.",
    price=49.99,
    category="Programming",
    level="beginner",
    duration_hours=10,
    is_published=True,
    passing_score=70,
)
db.add(course)
db.flush()

lessons = [
    Lesson(course_id=course.id, title="Introduction to Python", order=1, duration_minutes=15, is_preview=True,
           content="Welcome! In this lesson we cover what Python is and why it's great."),
    Lesson(course_id=course.id, title="Variables and Data Types", order=2, duration_minutes=20,
           content="Learn about integers, strings, floats, and booleans."),
    Lesson(course_id=course.id, title="Control Flow", order=3, duration_minutes=25,
           content="if/else, for loops, while loops — controlling program flow."),
    Lesson(course_id=course.id, title="Functions", order=4, duration_minutes=30,
           content="Defining reusable blocks of code with def."),
    Lesson(course_id=course.id, title="Lists and Dictionaries", order=5, duration_minutes=30,
           content="Python's most used data structures."),
]
db.add_all(lessons)
db.flush()

quiz = Quiz(course_id=course.id, title="Final Quiz", passing_score=70)
db.add(quiz)
db.flush()

questions = [
    Question(quiz_id=quiz.id, text="Which keyword defines a function in Python?",
             options_json=json.dumps(["func", "def", "define", "function"]), correct_answer=1),
    Question(quiz_id=quiz.id, text="What does len([1,2,3]) return?",
             options_json=json.dumps(["1", "2", "3", "4"]), correct_answer=2),
    Question(quiz_id=quiz.id, text="Which of these is a valid Python list?",
             options_json=json.dumps(['[1, 2, 3]', '{1, 2, 3}', '(1, 2, 3)', '<1, 2, 3>']), correct_answer=0),
]
db.add_all(questions)
db.commit()
print(f"Sample course created: '{course.title}' (id={course.id})")
db.close()
