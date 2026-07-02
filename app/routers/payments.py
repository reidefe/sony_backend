import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.payment import Payment
from app.schemas.payment import CheckoutCreate, CheckoutResponse, PaymentOut
from app.core.deps import get_current_user
from app.models.user import User
from app.services import stripe_service
from app.config import settings
from typing import List

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/checkout", response_model=CheckoutResponse)
def create_checkout(
    body: CheckoutCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = db.query(Course).filter(Course.id == body.course_id, Course.is_published == True).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if course.is_free or course.price == 0:
        raise HTTPException(status_code=400, detail="Course is free — enroll directly")

    already_enrolled = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id, Enrollment.course_id == body.course_id
    ).first()
    if already_enrolled:
        raise HTTPException(status_code=400, detail="Already enrolled")

    price_cents = int(course.price * 100)
    success_url = f"{settings.FRONTEND_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{settings.FRONTEND_URL}/courses/{course.id}"

    session = stripe_service.create_checkout_session(
        course_id=course.id,
        course_title=course.title,
        price_cents=price_cents,
        user_email=current_user.email,
        success_url=success_url,
        cancel_url=cancel_url,
    )

    payment = Payment(
        user_id=current_user.id,
        course_id=course.id,
        stripe_session_id=session.id,
        amount=course.price,
        currency="usd",
        status="pending",
    )
    db.add(payment)
    db.commit()

    return CheckoutResponse(checkout_url=session.url, session_id=session.id)


@router.post("/webhook", include_in_schema=False)
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
    db: Session = Depends(get_db),
):
    payload = await request.body()
    try:
        event = stripe_service.construct_webhook_event(payload, stripe_signature)
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        session_id = session["id"]
        course_id = int(session["metadata"]["course_id"])
        customer_email = session.get("customer_email")

        payment = db.query(Payment).filter(Payment.stripe_session_id == session_id).first()
        if payment and payment.status != "completed":
            payment.status = "completed"
            payment.stripe_payment_intent_id = session.get("payment_intent")

            # Create enrollment if not exists
            existing = db.query(Enrollment).filter(
                Enrollment.user_id == payment.user_id, Enrollment.course_id == course_id
            ).first()
            if not existing:
                db.add(Enrollment(user_id=payment.user_id, course_id=course_id))
            db.commit()

    return {"status": "ok"}


@router.get("/me", response_model=List[PaymentOut])
def my_payments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Payment).filter(Payment.user_id == current_user.id).all()
