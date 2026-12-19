from sqlalchemy.orm import Session

from ..models import Loan, Transaction


def outstanding_balance(db: Session, loan: Loan) -> float:
    principal_and_interest = loan.amount * (1 + loan.interest_rate / 100)
    payments = (
        db.query(Transaction)
        .filter(Transaction.loan_id == loan.id)
        .with_entities(Transaction.amount)
        .all()
    )
    return max(0.0, principal_and_interest - sum(amount for (amount,) in payments))


def is_overdue(db: Session, loan: Loan, now) -> bool:
    return (
        loan.due_date is not None
        and loan.due_date < now
        and loan.status.lower() not in {"paid", "closed", "cancelled"}
        and outstanding_balance(db, loan) > 0
    )
