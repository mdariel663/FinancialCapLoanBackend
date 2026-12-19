from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import String, cast
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Collateral, Loan, Transaction, User
from ..schemas import Loan as LoanResponse, LoanCreate, LoanUpdate
from ..services.crud import create_record, delete_record, get_record, list_records, update_record

router = APIRouter()


@router.post("/", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
def create_loan(loan: LoanCreate, db: Session = Depends(get_db)):
    if get_record(db, User, loan.borrower_id) is None:
        raise HTTPException(status_code=404, detail="Prestatario no encontrado")
    values = loan.dict(by_alias=False)
    if values["documents"] is None:
        values["documents"] = []
    return create_record(db, Loan, values)


@router.get("/", response_model=list[LoanResponse])
def get_loans(
    status: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Loan)
    if status:
        query = query.filter(Loan.status == status)
    if search:
        query = query.filter(cast(Loan.id, String).contains(search))
    return query.all()


@router.get("/{loanId}", response_model=LoanResponse)
def get_loan(loanId: int, db: Session = Depends(get_db)):
    loan = get_record(db, Loan, loanId)
    if loan is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    return loan


@router.put("/{loanId}", response_model=LoanResponse)
def update_loan(loanId: int, loan_update: LoanUpdate, db: Session = Depends(get_db)):
    loan = get_record(db, Loan, loanId)
    if loan is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    values = loan_update.dict(exclude_unset=True, by_alias=False)
    if not values:
        raise HTTPException(status_code=400, detail="Debe proporcionar al menos un campo para actualizar")
    if "borrower_id" in values and get_record(db, User, values["borrower_id"]) is None:
        raise HTTPException(status_code=404, detail="Prestatario no encontrado")
    return update_record(db, loan, values)


@router.delete("/{loanId}", status_code=status.HTTP_204_NO_CONTENT)
def delete_loan(loanId: int, db: Session = Depends(get_db)):
    loan = get_record(db, Loan, loanId)
    if loan is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    if db.query(Collateral.id).filter(Collateral.loan_id == loanId).first():
        raise HTTPException(status_code=409, detail="No se puede eliminar un préstamo con artículos pignorados asociados")
    if db.query(Transaction.id).filter(Transaction.loan_id == loanId).first():
        raise HTTPException(status_code=409, detail="No se puede eliminar un préstamo con transacciones asociadas")
    delete_record(db, loan)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
