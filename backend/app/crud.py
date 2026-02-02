from sqlalchemy.orm import Session
from sqlalchemy import select
from . import models, schemas, auth


def create_user(db: Session, user_in: schemas.UserCreate, is_admin: bool = False):
    hashed = auth.get_password_hash(user_in.password)
    user = models.User(email=user_in.email, full_name=user_in.full_name, age=user_in.age, hashed_password=hashed, is_admin=is_admin)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_email(db: Session, email: str):
    return db.execute(select(models.User).filter(models.User.email == email)).scalar_one_or_none()


def get_pending_users(db: Session):
    return db.execute(select(models.User).filter(models.User.status == models.UserStatus.PENDING)).scalars().all()


def set_user_status(db: Session, user_id: int, status: models.UserStatus):
    user = db.get(models.User, user_id)
    if not user:
        return None
    user.status = status
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
