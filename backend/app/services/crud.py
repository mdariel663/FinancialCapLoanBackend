from typing import Any, Type

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("La operación viola una restricción de datos") from exc


def list_records(db: Session, model: Type[Any]) -> list[Any]:
    return db.query(model).all()


def get_record(db: Session, model: Type[Any], record_id: int) -> Any | None:
    return db.query(model).filter(model.id == record_id).first()


def create_record(db: Session, model: Type[Any], values: dict[str, Any]) -> Any:
    record = model(**values)
    db.add(record)
    _commit(db)
    db.refresh(record)
    return record


def update_record(db: Session, record: Any, values: dict[str, Any]) -> Any:
    for key, value in values.items():
        setattr(record, key, value)
    _commit(db)
    db.refresh(record)
    return record


def delete_record(db: Session, record: Any) -> None:
    db.delete(record)
    _commit(db)
