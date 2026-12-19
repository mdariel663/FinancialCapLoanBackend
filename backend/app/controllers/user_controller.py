from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Loan, User
from ..schemas import UserResponse, UserUpdate
from ..services.crud import delete_record, get_record, list_records, update_record

router = APIRouter()


@router.get("/", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return list_records(db, User)


@router.get("/{userId}", response_model=UserResponse)
def get_user(userId: int, db: Session = Depends(get_db)):
    user = get_record(db, User, userId)
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


@router.put("/{userId}", response_model=UserResponse)
def update_user(userId: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    user = get_record(db, User, userId)
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    values = user_update.dict(exclude_unset=True)
    if not values:
        raise HTTPException(status_code=400, detail="Debe proporcionar al menos un campo para actualizar")
    if "username" in values:
        existing = db.query(User).filter(User.username == values["username"], User.id != userId).first()
        if existing:
            raise HTTPException(status_code=409, detail="El nombre de usuario ya está registrado")
    try:
        return update_record(db, user, values)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail="El nombre de usuario ya está registrado") from exc


@router.delete("/{userId}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(userId: int, db: Session = Depends(get_db)):
    user = get_record(db, User, userId)
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if db.query(Loan.id).filter(Loan.borrower_id == userId).first():
        raise HTTPException(status_code=409, detail="No se puede eliminar un usuario con préstamos asociados")
    delete_record(db, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
