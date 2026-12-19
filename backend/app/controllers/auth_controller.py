from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas import LoginRequest, UserCreate, UserResponse
from ..services.auth import get_user_by_username, hash_password, verify_password
from ..services.crud import create_record

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_username(db, user.username):
        raise HTTPException(status_code=409, detail="El nombre de usuario ya está registrado")
    try:
        db_user = create_record(
            db,
            User,
            {"username": user.username, "password": hash_password(user.password), "role": user.role},
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail="El nombre de usuario ya está registrado") from exc
    return db_user


@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_username(db, credentials.username)
    if user is None or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales incorrectas")
    return {"message": "Inicio de sesión exitoso", "user": UserResponse.from_orm(user)}
