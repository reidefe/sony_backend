import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from sqladmin import Admin
from sqladmin.authentication import AuthenticationBackend

from app.config import settings
from app.database import engine, Base
from app.models import *  # noqa: F401,F403 — ensures all models are registered with Base
from app.routers import auth, courses, enrollments, payments, certificates, admin_courses
from app.admin.views import (
    UserAdmin, CourseAdmin, LessonAdmin, QuizAdmin, QuestionAdmin,
    EnrollmentAdmin, PaymentAdmin, CertificateAdmin,
)


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Educational Portal API",
    description="Backend for an educational portal with courses, payments, and certificates.",
    version="1.0.0",
)

# CORS — adjust origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session middleware is required by sqladmin's auth backend
app.add_middleware(SessionMiddleware, secret_key=settings.ADMIN_SECRET_KEY)

# ---------------------------------------------------------------------------
# Database tables (for dev convenience; use Alembic in production)
# ---------------------------------------------------------------------------

@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    for sub in ("thumbnails", "lessons", "certificates"):
        os.makedirs(os.path.join(settings.UPLOAD_DIR, sub), exist_ok=True)


# ---------------------------------------------------------------------------
# Static file serving (uploads)
# ---------------------------------------------------------------------------

uploads_dir = settings.UPLOAD_DIR if os.path.isabs(settings.UPLOAD_DIR) else os.path.join(os.getcwd(), "uploads")
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------

PREFIX = "/api/v1"
app.include_router(auth.router, prefix=PREFIX)
app.include_router(courses.router, prefix=PREFIX)
app.include_router(enrollments.router, prefix=PREFIX)
app.include_router(payments.router, prefix=PREFIX)
app.include_router(certificates.router, prefix=PREFIX)
app.include_router(admin_courses.router, prefix=PREFIX)


@app.get("/", tags=["health"])
def health():
    return {"status": "ok", "service": "educational-portal-api"}


# ---------------------------------------------------------------------------
# SQLAdmin
# ---------------------------------------------------------------------------

class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        if (
            form.get("username") == settings.ADMIN_USERNAME
            and form.get("password") == settings.ADMIN_PASSWORD
        ):
            request.session["authenticated"] = True
            return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return request.session.get("authenticated", False)


admin = Admin(
    app,
    engine,
    authentication_backend=AdminAuth(secret_key=settings.ADMIN_SECRET_KEY),
    title="Portal Admin",
    base_url="/admin",
)

admin.add_view(UserAdmin)
admin.add_view(CourseAdmin)
admin.add_view(LessonAdmin)
admin.add_view(QuizAdmin)
admin.add_view(QuestionAdmin)
admin.add_view(EnrollmentAdmin)
admin.add_view(PaymentAdmin)
admin.add_view(CertificateAdmin)
