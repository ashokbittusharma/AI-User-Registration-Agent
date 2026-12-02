import secrets
import hashlib
import hmac
import smtplib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from sqlalchemy.orm import Session

from app.models.user import OTPCode
from app.config import settings


def generate_otp():

    return f"{secrets.randbelow(1000000):06d}"


def hash_otp(email: str, otp: str):

    return hmac.new(
        settings.OTP_SECRET.encode(),
        f"{email.lower()}:{otp}".encode(),
        hashlib.sha256
    ).hexdigest()


def send_email_otp(email: str, otp: str):

    message = EmailMessage()

    message["Subject"] = "Your registration verification code"
    message["From"] = settings.SMTP_FROM
    message["To"] = email

    message.set_content(
        f"Your verification code is {otp}.\n"
        f"It expires in {settings.OTP_EXPIRY_MINUTES} minutes."
    )

    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT
    ) as server:

        server.starttls()

        server.login(
            settings.SMTP_USERNAME,
            settings.SMTP_PASSWORD
        )

        server.send_message(message)


def create_and_send_otp(db: Session, email: str):

    otp = generate_otp()

    expires_at = datetime.now(timezone.utc).replace(
        tzinfo=None
    ) + timedelta(
        minutes=settings.OTP_EXPIRY_MINUTES
    )

    # Invalidate previous unused codes.
    db.query(OTPCode).filter(
        OTPCode.email == email,
        OTPCode.consumed == False
    ).update(
        {"consumed": True},
        synchronize_session=False
    )

    record = OTPCode(
        email=email,
        otp_hash=hash_otp(email, otp),
        expires_at=expires_at
    )

    db.add(record)
    db.commit()

    try:
        send_email_otp(email, otp)
    except Exception:
        db.delete(record)
        db.commit()
        raise

    return True


def verify_otp(db: Session, email: str, otp: str):

    record = db.query(OTPCode).filter(
        OTPCode.email == email,
        OTPCode.consumed == False
    ).order_by(
        OTPCode.id.desc()
    ).with_for_update().first()

    if not record:
        return False

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if record.expires_at < now:
        record.consumed = True
        db.commit()
        return False

    if record.attempts >= 5:
        record.consumed = True
        db.commit()
        return False

    record.attempts += 1

    expected_hash = hash_otp(email, otp)

    is_valid = hmac.compare_digest(
        record.otp_hash,
        expected_hash
    )

    if is_valid:
        record.consumed = True

    db.commit()

    return is_valid