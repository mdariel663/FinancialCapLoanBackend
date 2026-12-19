from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Collateral, Loan
from ..schemas import Collateral as CollateralResponse, CollateralCreate, CollateralUpdate
from ..services.crud import create_record, delete_record, get_record, list_records, update_record

router = APIRouter()


@router.post("/", response_model=CollateralResponse, status_code=status.HTTP_201_CREATED)
def create_collateral(collateral: CollateralCreate, db: Session = Depends(get_db)):
    if get_record(db, Loan, collateral.loan_id) is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    return create_record(db, Collateral, collateral.dict(by_alias=False))


@router.get("/", response_model=list[CollateralResponse])
def get_collaterals(db: Session = Depends(get_db)):
    return list_records(db, Collateral)


@router.get("/{collateralId}", response_model=CollateralResponse)
def get_collateral(collateralId: int, db: Session = Depends(get_db)):
    collateral = get_record(db, Collateral, collateralId)
    if collateral is None:
        raise HTTPException(status_code=404, detail="Artículo pignorado no encontrado")
    return collateral


@router.put("/{collateralId}", response_model=CollateralResponse)
def update_collateral(
    collateralId: int,
    collateral_update: CollateralUpdate,
    db: Session = Depends(get_db),
):
    collateral = get_record(db, Collateral, collateralId)
    if collateral is None:
        raise HTTPException(status_code=404, detail="Artículo pignorado no encontrado")
    values = collateral_update.dict(exclude_unset=True)
    if not values:
        raise HTTPException(status_code=400, detail="Debe proporcionar al menos un campo para actualizar")
    return update_record(db, collateral, values)


@router.delete("/{collateralId}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collateral(collateralId: int, db: Session = Depends(get_db)):
    collateral = get_record(db, Collateral, collateralId)
    if collateral is None:
        raise HTTPException(status_code=404, detail="Artículo pignorado no encontrado")
    delete_record(db, collateral)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
