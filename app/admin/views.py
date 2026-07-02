from sqladmin import ModelView
from wtforms import validators
from app.models.user import User
from app.models.course import Course, Lesson, Quiz, Question
from app.models.enrollment import Enrollment, LessonProgress
from app.models.payment import Payment
from app.models.certificate import Certificate


class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-users"
    column_list = [User.id, User.email, User.full_name, User.is_admin, User.is_active, User.created_at]
    column_searchable_list = [User.email, User.full_name]
    column_sortable_list = [User.id, User.email, User.created_at]
    column_filters = [User.is_admin, User.is_active]
    form_excluded_columns = [User.password_hash, User.enrollments, User.payments, User.certificates]
    can_delete = True
    page_size = 25


class CourseAdmin(ModelView, model=Course):
    name = "Course"
    name_plural = "Courses"
    icon = "fa-solid fa-book"
    column_list = [
        Course.id, Course.title, Course.category, Course.level,
        Course.price, Course.is_published, Course.is_free, Course.created_at,
    ]
    column_searchable_list = [Course.title, Course.category]
    column_sortable_list = [Course.id, Course.title, Course.price, Course.created_at]
    column_filters = [Course.is_published, Course.is_free, Course.level, Course.category]
    form_excluded_columns = [Course.enrollments, Course.payments, Course.certificates]
    # Allow admins to upload thumbnail through the form
    form_ajax_refs = {}
    can_create = True
    can_edit = True
    can_delete = True
    page_size = 20


class LessonAdmin(ModelView, model=Lesson):
    name = "Lesson"
    name_plural = "Lessons"
    icon = "fa-solid fa-play-circle"
    column_list = [Lesson.id, Lesson.course_id, Lesson.title, Lesson.order, Lesson.duration_minutes, Lesson.is_preview]
    column_searchable_list = [Lesson.title]
    column_sortable_list = [Lesson.id, Lesson.order, Lesson.course_id]
    column_filters = [Lesson.is_preview, Lesson.course_id]
    form_excluded_columns = [Lesson.progress]
    can_create = True
    can_edit = True
    can_delete = True
    page_size = 25


class QuizAdmin(ModelView, model=Quiz):
    name = "Quiz"
    name_plural = "Quizzes"
    icon = "fa-solid fa-question-circle"
    column_list = [Quiz.id, Quiz.course_id, Quiz.title, Quiz.passing_score]
    column_sortable_list = [Quiz.id, Quiz.course_id]
    form_excluded_columns = [Quiz.questions]
    can_create = True
    can_edit = True
    can_delete = True


class QuestionAdmin(ModelView, model=Question):
    name = "Question"
    name_plural = "Questions"
    icon = "fa-solid fa-circle-question"
    column_list = [Question.id, Question.quiz_id, Question.text, Question.correct_answer]
    column_searchable_list = [Question.text]
    column_sortable_list = [Question.id, Question.quiz_id]
    can_create = True
    can_edit = True
    can_delete = True


class EnrollmentAdmin(ModelView, model=Enrollment):
    name = "Enrollment"
    name_plural = "Enrollments"
    icon = "fa-solid fa-graduation-cap"
    column_list = [
        Enrollment.id, Enrollment.user_id, Enrollment.course_id,
        Enrollment.progress_percent, Enrollment.is_completed,
        Enrollment.quiz_score, Enrollment.enrolled_at,
    ]
    column_sortable_list = [Enrollment.id, Enrollment.enrolled_at, Enrollment.progress_percent]
    column_filters = [Enrollment.is_completed, Enrollment.course_id]
    can_create = False
    can_edit = True
    can_delete = True
    page_size = 30


class PaymentAdmin(ModelView, model=Payment):
    name = "Payment"
    name_plural = "Payments"
    icon = "fa-solid fa-credit-card"
    column_list = [
        Payment.id, Payment.user_id, Payment.course_id,
        Payment.amount, Payment.currency, Payment.status, Payment.created_at,
    ]
    column_sortable_list = [Payment.id, Payment.amount, Payment.created_at]
    column_filters = [Payment.status, Payment.currency]
    can_create = False
    can_edit = False
    can_delete = False  # Payments are read-only in admin
    page_size = 30


class CertificateAdmin(ModelView, model=Certificate):
    name = "Certificate"
    name_plural = "Certificates"
    icon = "fa-solid fa-certificate"
    column_list = [
        Certificate.id, Certificate.user_id, Certificate.course_id,
        Certificate.certificate_number, Certificate.issued_at,
    ]
    column_searchable_list = [Certificate.certificate_number]
    column_sortable_list = [Certificate.id, Certificate.issued_at]
    can_create = True
    can_edit = False
    can_delete = True
    page_size = 25
