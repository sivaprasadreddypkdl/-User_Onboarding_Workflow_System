from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from . import models, schemas, crud, auth, database, tasks, config
from .database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title='User Onboarding')

# Allow browser-based admin UI to call API during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event('startup')
def startup():
    # create initial admin if configured
    from .config import settings
    # ensure DB has the new `age` column (safe for dev/demo)
    with engine.begin() as conn:
        conn.exec_driver_sql("ALTER TABLE IF EXISTS users ADD COLUMN IF NOT EXISTS age integer;")

    db = next(database.get_db())
    if settings.initial_admin_email and settings.initial_admin_password:
        existing = crud.get_user_by_email(db, settings.initial_admin_email)
        if not existing:
            crud.create_user(db, schemas.UserCreate(email=settings.initial_admin_email, password=settings.initial_admin_password, full_name='Administrator'), is_admin=True)


@app.post('/register', response_model=schemas.UserOut)
def register(payload: schemas.UserCreate, db: Session = Depends(database.get_db)):
    if crud.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail='Email already registered')
    user = crud.create_user(db, payload)
    tasks.notify_admin_new_user.delay(user.id, user.email)
    return user


@app.post('/token', response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = crud.get_user_by_email(db, form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail='Incorrect username or password')
    token = auth.create_access_token({'sub': user.email})
    return {'access_token': token, 'token_type': 'bearer'}


@app.get('/me', response_model=schemas.UserOut)
def me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


@app.get('/admin/pending', response_model=list[schemas.UserOut])
def list_pending(admin: models.User = Depends(auth.get_current_admin), db: Session = Depends(database.get_db)):
    return crud.get_pending_users(db)


@app.post('/admin/approve/{user_id}', response_model=schemas.UserOut)
def approve_user(user_id: int, admin: models.User = Depends(auth.get_current_admin), db: Session = Depends(database.get_db)):
    user = crud.set_user_status(db, user_id, models.UserStatus.APPROVED)
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    return user


@app.post('/admin/reject/{user_id}', response_model=schemas.UserOut)
def reject_user(user_id: int, admin: models.User = Depends(auth.get_current_admin), db: Session = Depends(database.get_db)):
    user = crud.set_user_status(db, user_id, models.UserStatus.REJECTED)
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    return user
