from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import SupportMessage
from ..schemas import SupportMessageCreate, SupportMessageResponse
from ..services.crud import create_record

router = APIRouter()


@router.post("/message", response_model=SupportMessageResponse, status_code=status.HTTP_201_CREATED)
def submit_support_message(message: SupportMessageCreate, db: Session = Depends(get_db)):
    return create_record(db, SupportMessage, message.dict())
