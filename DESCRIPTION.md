# Educational Portal — Backend Setup Guide

A FastAPI backend for an educational portal with course management, Stripe payments, PDF certificate generation, and a built-in admin panel. Fully dockerized for easy deployment.

---

## Table of Contents

1. [Tech Stack](#tech-stack)
2. [Prerequisites](#prerequisites)
3. [Project Structure](#project-structure)
4. [Local Development Setup](#local-development-setup)
5. [Environment Variables](#environment-variables)
6. [Running with Docker](#running-with-docker)
7. [Database Migrations](#database-migrations)
8. [Seeding Initial Data](#seeding-initial-data)
9. [Admin Panel](#admin-panel)
10. [API Overview](#api-overview)
11. [Stripe Integration](#stripe-integration)
12. [Certificate Generation](#certificate-generation)
13. [File Uploads](#file-uploads)
14. [Frontend Integration](#frontend-integration)
15. [Production Deployment](#production-deployment)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | PostgreSQL 15 |
| ORM | SQLAlchemy 2 |
| Migrations | Alembic |
| Admin UI | SQLAdmin |
| Payments | Stripe Checkout |
| PDF Certificates | ReportLab |
| Auth | JWT (python-jose) |
| File Storage | Local disk (Docker volume) |
| Containerization | Docker + Docker Compose |

---

## Prerequisites

Before you begin, make sure you have:

- **Docker Desktop** installed and running — [https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)
- **Python 3.11+** (only needed for local dev without Docker)
- A **Stripe account** — [https://stripe.com](https://stripe.com) (free to create, test keys available immediately)
- A **Stripe CLI** (optional, for testing webhooks locally) — [https://stripe.com/docs/stripe-cli](https://stripe.com/docs/stripe-cli)

---

## Project Structure

```
portal_back/
├── app/
│   ├── main.py                  # App entry point, middleware, admin wiring
│   ├── config.py                # All settings read from environment
│   ├── database.py              # SQLAlchemy engine and session
│   ├── models/
│   │   ├── user.py              # User accounts
│   │   ├── course.py            # Course, Lesson, Quiz, Question
│   │   ├── enrollment.py        # Enrollment, LessonProgress
│   │   ├── payment.py           # Payment records (Stripe)
│   │   └── certificate.py       # Issued certificates
│   ├── schemas/                 # Pydantic request/response shapes
│   ├── core/
│   │   ├── security.py          # JWT creation/verification, password hashing
│   │   └── deps.py              # FastAPI dependencies (get_current_user, etc.)
│   ├── routers/
│   │   ├── auth.py              # /register, /login, /me
│   │   ├── courses.py           # Course listing and detail
│   │   ├── enrollments.py       # Enroll, lesson progress, quiz submit
│   │   ├── payments.py          # Stripe checkout, webhook
│   │   ├── certificates.py      # Download and verify certificates
│   │   └── admin_courses.py     # Admin REST API for course/media management
│   ├── admin/
│   │   └── views.py             # SQLAdmin model views
│   └── services/
│       ├── stripe_service.py    # Stripe API wrapper
│       ├── certificate_service.py  # PDF generation via ReportLab
│       └── storage_service.py   # File upload handling
├── scripts/
│   ├── seed_admin.py            # Create the first admin user
│   └── seed_sample_course.py    # Create a sample course with lessons and quiz
├── alembic/                     # Database migration files
├── uploads/                     # Where uploaded files are stored (Docker volume)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Local Development Setup

If you want to run the app directly on your machine without Docker:

### 1. Clone / navigate to the project

```bash
cd portal_back
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up a local PostgreSQL database

You can use Docker just for the database:

```bash
docker run -d \
  --name portal_postgres \
  -e POSTGRES_USER=portal_user \
  -e POSTGRES_PASSWORD=portal_pass \
  -e POSTGRES_DB=portal_db \
  -p 5432:5432 \
  postgres:15-alpine
```

### 5. Create your `.env` file

```bash
cp .env.example .env
```

Edit `.env` and update `DATABASE_URL` to point to localhost:

```
DATABASE_URL=postgresql://portal_user:portal_pass@localhost:5432/portal_db
```

### 6. Run the development server

```bash
uvicorn app.main:app --reload --port 8000
```

The app auto-creates all database tables on first startup.

---

## Environment Variables

Copy `.env.example` to `.env` and fill in the values:

```env
# Database connection string
DATABASE_URL=postgresql://portal_user:portal_pass@postgres:5432/portal_db

# JWT signing key — generate a strong random value:
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your-random-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440   # 24 hours

# Stripe keys — from https://dashboard.stripe.com/apikeys
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...

# URLs
BASE_URL=http://localhost:8000          # This server's public URL
FRONTEND_URL=http://localhost:3000      # Your frontend URL (for CORS + Stripe redirects)

# File upload directory (inside the container)
UPLOAD_DIR=/app/uploads

# Admin panel credentials
ADMIN_USERNAME=admin
ADMIN_PASSWORD=choose-a-strong-password
ADMIN_SECRET_KEY=another-random-secret-for-session-cookies
```

> **Security note:** Never commit your real `.env` file to git. The `.env.example` is safe to commit — it contains no real secrets.

---

## Running with Docker

This is the recommended and easiest way to run everything.

### Start all services

```bash
docker compose up -d
```

This starts:
- `portal_api` — the FastAPI app on port 8000
- `portal_postgres` — PostgreSQL database on port 5432 (internal only)

### Stop all services

```bash
docker compose down
```

### View logs

```bash
# All services
docker compose logs -f

# Only the API
docker compose logs -f api
```

### Rebuild after code changes

```bash
docker compose up -d --build
```

### Optional: pgAdmin (database browser)

```bash
docker compose --profile tools up -d
```

Then open `http://localhost:5050` and log in with:
- Email: `admin@portal.local`
- Password: `admin123`

Add a new server in pgAdmin:
- Host: `postgres`
- Port: `5432`
- Username: `portal_user`
- Password: `portal_pass`
- Database: `portal_db`

---

## Database Migrations

The app auto-creates all tables on startup for convenience in development. For production, use Alembic migrations instead.

### Generate a new migration after changing models

```bash
docker compose exec api alembic revision --autogenerate -m "describe your change"
```

### Apply all pending migrations

```bash
docker compose exec api alembic upgrade head
```

### Roll back one migration

```bash
docker compose exec api alembic downgrade -1
```

### View migration history

```bash
docker compose exec api alembic history
```

---

## Seeding Initial Data

### Create the admin user

Run this once after the containers are up:

```bash
docker compose exec api python -m scripts.seed_admin
```

Default credentials: `admin@portal.local` / `admin123`

You can override these with environment variables:

```bash
docker compose exec -e ADMIN_EMAIL=you@example.com \
                    -e ADMIN_PASSWORD=yourpassword \
                    -e ADMIN_NAME="Your Name" \
                    api python -m scripts.seed_admin
```

### Create a sample course (optional)

```bash
docker compose exec api python -m scripts.seed_sample_course
```

This creates a "Python for Beginners" course with 5 lessons and a 3-question quiz at $49.99.

---

## Admin Panel

The admin panel is available at:

```
http://localhost:8000/admin
```

Log in with the `ADMIN_USERNAME` and `ADMIN_PASSWORD` from your `.env` file.

### What you can do in the admin panel

| Section | Create | Edit | Delete | Notes |
|---|---|---|---|---|
| Users | — | Yes | Yes | Cannot set password here; use API |
| Courses | Yes | Yes | Yes | Main place to manage courses |
| Lessons | Yes | Yes | Yes | Set order, duration, preview flag |
| Quizzes | Yes | Yes | Yes | One quiz per course |
| Questions | Yes | Yes | Yes | Add questions with options + correct answer |
| Enrollments | No | Yes | Yes | Read-mostly; view student progress |
| Payments | No | No | No | Read-only audit trail |
| Certificates | Yes | No | Yes | Auto-issued on quiz pass |

### Creating a course via admin panel (step by step)

1. Go to `http://localhost:8000/admin`
2. Click **Courses → Create**
3. Fill in: title, description, price, category, level, passing score
4. Set **Is Published** to checked when ready for students
5. Set **Is Free** if no payment is required
6. Save the course
7. Go to **Lessons → Create**, select your course, add each lesson in order
8. Go to **Quizzes → Create**, select your course, set the passing score
9. Go to **Questions → Create**, select your quiz, add each question with options (as a JSON array) and the correct answer index (0-based)

### Creating a course via REST API (with media upload)

Admins can also create courses programmatically using the REST endpoint, which supports file uploads in a single request:

```bash
curl -X POST http://localhost:8000/api/v1/admin/courses \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "title=My Course" \
  -F "description=Full description here" \
  -F "price=29.99" \
  -F "category=Design" \
  -F "level=beginner" \
  -F "is_published=true" \
  -F "thumbnail=@/path/to/thumbnail.jpg"
```

Add a lesson with video:

```bash
curl -X POST http://localhost:8000/api/v1/admin/courses/1/lessons \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "title=Introduction" \
  -F "content=Lesson description text" \
  -F "order=1" \
  -F "duration_minutes=15" \
  -F "is_preview=true" \
  -F "video=@/path/to/lesson.mp4"
```

Add a quiz with questions:

```bash
curl -X POST http://localhost:8000/api/v1/admin/courses/1/quiz \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "title=Final Quiz" \
  -F "passing_score=70" \
  -F 'questions_json=[{"text":"What is 2+2?","options":["3","4","5","6"],"correct_answer":1}]'
```

---

## API Overview

Interactive API documentation is available at:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

### Auth endpoints

```
POST /api/v1/auth/register    Register a new user
POST /api/v1/auth/login       Get a JWT token
GET  /api/v1/auth/me          Get current user profile
```

### Course endpoints

```
GET  /api/v1/courses                    List all published courses
GET  /api/v1/courses/{id}               Course detail + lessons (preview only if not enrolled)
GET  /api/v1/courses/{id}/lessons       Full lesson list (requires enrollment)
```

### Enrollment endpoints

```
GET  /api/v1/enrollments/me                               My enrolled courses + progress
POST /api/v1/enrollments/{course_id}                      Enroll in a free course
POST /api/v1/enrollments/{course_id}/lessons/{id}/complete  Mark a lesson complete
POST /api/v1/enrollments/{course_id}/quiz/submit          Submit quiz answers
```

Quiz submit body:
```json
{ "answers": [0, 2, 1] }
```
Each number is the 0-based index of the chosen option. If the score meets the passing threshold, a certificate is automatically generated.

### Payment endpoints

```
POST /api/v1/payments/checkout    Create a Stripe Checkout session (returns redirect URL)
POST /api/v1/payments/webhook     Stripe webhook (auto-enrolls user on payment success)
GET  /api/v1/payments/me          My payment history
```

### Certificate endpoints

```
GET  /api/v1/certificates/me                   My certificates
GET  /api/v1/certificates/{number}/download    Download certificate as PDF
GET  /api/v1/certificates/verify/{number}      Publicly verify a certificate (no auth needed)
```

### Admin endpoints (JWT required, must be admin)

```
POST   /api/v1/admin/courses                         Create course (multipart, supports thumbnail upload)
PATCH  /api/v1/admin/courses/{id}                    Update course
DELETE /api/v1/admin/courses/{id}                    Delete course
POST   /api/v1/admin/courses/{id}/lessons            Add lesson (multipart, supports video upload)
DELETE /api/v1/admin/courses/{id}/lessons/{lid}      Delete lesson
POST   /api/v1/admin/courses/{id}/quiz               Create quiz with questions
```

---

## Stripe Integration

### 1. Get your API keys

Log in to [https://dashboard.stripe.com/apikeys](https://dashboard.stripe.com/apikeys) and copy:
- **Publishable key** → `STRIPE_PUBLISHABLE_KEY`
- **Secret key** → `STRIPE_SECRET_KEY`

Use the **test mode** keys (prefixed `pk_test_` / `sk_test_`) during development.

### 2. Set up the webhook

#### For local development (using Stripe CLI):

```bash
# Install Stripe CLI, then:
stripe login
stripe listen --forward-to http://localhost:8000/api/v1/payments/webhook
```

The CLI prints a webhook signing secret (`whsec_...`) — copy it into `STRIPE_WEBHOOK_SECRET`.

#### For production:

1. Go to [https://dashboard.stripe.com/webhooks](https://dashboard.stripe.com/webhooks)
2. Click **Add endpoint**
3. URL: `https://yourdomain.com/api/v1/payments/webhook`
4. Event to listen for: `checkout.session.completed`
5. Copy the **Signing secret** into `STRIPE_WEBHOOK_SECRET`

### 3. Payment flow

```
Frontend                    Backend                     Stripe
   |                           |                           |
   |-- POST /payments/checkout -->|                           |
   |                           |-- Create Checkout Session -->|
   |                           |<-- session.url, session.id --|
   |<-- { checkout_url } ------|                           |
   |                           |                           |
   |-- Redirect user to checkout_url ---------------------->|
   |                           |                           |
   |                           |    (user pays on Stripe)  |
   |                           |<-- webhook: session.completed
   |                           |   (auto-creates enrollment)|
   |<-- Stripe redirects to FRONTEND_URL/payment/success ---|
```

---

## Certificate Generation

Certificates are generated as PDF files using ReportLab when a student passes a quiz.

- Stored at: `/app/uploads/certificates/CERT-XXXX-XXXXXX-XXXXXX.pdf`
- Accessible via: `GET /api/v1/certificates/{number}/download`
- Publicly verifiable via: `GET /api/v1/certificates/verify/{number}`

The certificate includes:
- Student full name
- Course title
- Final quiz score
- Date of issue
- Unique certificate number

To customize the certificate design, edit `app/services/certificate_service.py`. The `_draw_certificate` function controls all layout, colors, and text.

---

## File Uploads

Uploaded files are stored in the `uploads/` directory, which is mounted as a Docker named volume (`uploads_data`) so files persist across container restarts.

| Type | Subfolder | Max size | Allowed formats |
|---|---|---|---|
| Course thumbnails | `uploads/thumbnails/` | 5 MB | JPEG, PNG, WebP, GIF |
| Lesson videos | `uploads/lessons/` | 500 MB | MP4, WebM, OGG |
| Lesson attachments | `uploads/lessons/` | 50 MB | PDF, images |
| Certificates | `uploads/certificates/` | — | PDF (auto-generated) |

Files are served as static assets at `/uploads/*`. For example, a thumbnail saved as `uploads/thumbnails/abc123.jpg` is accessible at `http://localhost:8000/uploads/thumbnails/abc123.jpg`.

> **For production:** Replace local storage with an S3-compatible service (AWS S3, Cloudflare R2, MinIO). Update `storage_service.py` to use `boto3` instead of writing to disk.

---

## Frontend Integration

### Authentication

1. Call `POST /api/v1/auth/login` with `{ "email": "...", "password": "..." }`
2. Store the returned `access_token` in localStorage or a cookie
3. Send it as a header on all protected requests: `Authorization: Bearer <token>`

### Enrolling in a paid course

```javascript
// 1. Create checkout session
const res = await fetch('/api/v1/payments/checkout', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
  body: JSON.stringify({ course_id: 5 })
});
const { checkout_url } = await res.json();

// 2. Redirect user to Stripe
window.location.href = checkout_url;

// 3. After payment, Stripe redirects back to:
//    FRONTEND_URL/payment/success?session_id=cs_test_...
//    The backend webhook has already created the enrollment by this point.
```

### Submitting a quiz

```javascript
const res = await fetch(`/api/v1/enrollments/${courseId}/quiz/submit`, {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
  body: JSON.stringify({ answers: [0, 2, 1, 3] })  // index of chosen option per question
});
const result = await res.json();
// result: { score: 75.0, passed: true, passing_score: 70, correct_count: 3, total_questions: 4 }
```

### Downloading a certificate

```javascript
window.open(`/api/v1/certificates/${certNumber}/download`, '_blank');
```

---

## Production Deployment

### 1. Update `.env` for production

```env
SECRET_KEY=<64-char random hex>
ADMIN_PASSWORD=<strong password>
ADMIN_SECRET_KEY=<another random hex>
BASE_URL=https://api.yourdomain.com
FRONTEND_URL=https://yourdomain.com
STRIPE_SECRET_KEY=sk_live_...       # Switch to live keys
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

### 2. Disable auto table creation

In `app/main.py`, remove or guard the `create_tables` startup handler and rely solely on Alembic:

```python
@app.on_event("startup")
def create_tables():
    # Comment out for production — use: docker compose exec api alembic upgrade head
    # Base.metadata.create_all(bind=engine)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
```

### 3. Run migrations before starting

```bash
docker compose exec api alembic upgrade head
```

### 4. Put a reverse proxy in front

Use Nginx or Caddy to handle HTTPS and proxy to port 8000. Example minimal Nginx config:

```nginx
server {
    listen 443 ssl;
    server_name api.yourdomain.com;

    ssl_certificate     /etc/ssl/certs/fullchain.pem;
    ssl_certificate_key /etc/ssl/private/privkey.pem;

    client_max_body_size 512M;   # Match your max video upload size

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. Persist uploads externally

In production, back up the `uploads_data` Docker volume regularly, or migrate to S3 by updating `storage_service.py`.

---

## Quick Reference

```bash
# Start
docker compose up -d

# Stop
docker compose down

# View logs
docker compose logs -f api

# Rebuild after code changes
docker compose up -d --build

# Run a migration
docker compose exec api alembic upgrade head

# Create admin user
docker compose exec api python -m scripts.seed_admin

# Open a shell inside the container
docker compose exec api bash

# Interactive Python shell with app context
docker compose exec api python
```

**API docs:** `http://localhost:8000/docs`
**Admin panel:** `http://localhost:8000/admin`
