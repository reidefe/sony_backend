import stripe
from app.config import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_checkout_session(
    course_id: int,
    course_title: str,
    price_cents: int,
    user_email: str,
    success_url: str,
    cancel_url: str,
) -> stripe.checkout.Session:
    return stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "product_data": {"name": course_title},
                    "unit_amount": price_cents,
                },
                "quantity": 1,
            }
        ],
        mode="payment",
        customer_email=user_email,
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"course_id": str(course_id)},
    )


def construct_webhook_event(payload: bytes, sig_header: str) -> stripe.Event:
    return stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)


def retrieve_session(session_id: str) -> stripe.checkout.Session:
    return stripe.checkout.Session.retrieve(session_id)
