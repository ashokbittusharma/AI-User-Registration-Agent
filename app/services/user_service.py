from sqlalchemy.orm import Session

from app.models.user import User


def check_existing_user(db: Session, email: str):

    return db.query(User).filter(
        User.email == email
    ).first()


def register_user(
    db: Session,
    full_name: str,
    email: str,
    phone: str
):

    existing_user = check_existing_user(
        db,
        email
    )

    if existing_user:
        raise ValueError("User already exists")

    user = User(
        full_name=full_name,
        email=email.lower(),
        phone=phone,
        is_verified=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user