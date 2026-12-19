from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Loan, Transaction
from ..schemas import Transaction as TransactionResponse, TransactionCreate
from ..services.crud import create_record, delete_record, get_record, list_records
from ..services.loans import is_overdue

router = APIRouter()


@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(transaction: TransactionCreate, db: Session = Depends(get_db)):
    loan = get_record(db, Loan, transaction.loan_id)
    if loan is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    paid = sum(
        amount
        for (amount,) in db.query(Transaction.amount)
        .filter(Transaction.loan_id == loan.id)
        .all()
    )
    if paid + transaction.amount > loan.amount * (1 + loan.interest_rate / 100):
        raise HTTPException(status_code=400, detail="El pago supera el saldo pendiente")
    values = transaction.dict(by_alias=False)
    if values["date"] is None:
        values["date"] = datetime.utcnow()
    return create_record(db, Transaction, values)


@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
    status_filter: str | None = Query(default=None, alias="status"),
    dateRange: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Transaction)
    if status_filter:
        query = query.join(Loan).filter(Loan.status == status_filter)
    if dateRange:
        try:
            parts = dateRange.split(",")
            if len(parts) != 2:
                raise ValueError
            start = datetime.fromisoformat(parts[0].strip())
            end = datetime.fromisoformat(parts[1].strip())
        except ValueError:
            raise HTTPException(status_code=400, detail="dateRange debe tener el formato inicio,fin (ISO 8601)")
        if start > end:
            raise HTTPException(status_code=400, detail="La fecha inicial debe ser anterior a la fecha final")
        query = query.filter(Transaction.date >= start, Transaction.date <= end)
    return query.all()


@router.get("/vencidas", response_model=list[TransactionResponse])
def get_overdue_transactions(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    overdue_loans = [loan.id for loan in db.query(Loan).all() if is_overdue(db, loan, now)]
    if not overdue_loans:
        return []
    return db.query(Transaction).filter(Transaction.loan_id.in_(overdue_loans)).all()


@router.get("/{transactionId}", response_model=TransactionResponse)
def get_transaction(transactionId: int, db: Session = Depends(get_db)):
    transaction = get_record(db, Transaction, transactionId)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transacción no encontrada")
    return transaction


@router.delete("/{transactionId}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transactionId: int, db: Session = Depends(get_db)):
    transaction = get_record(db, Transaction, transactionId)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transacción no encontrada")
    delete_record(db, transaction)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
