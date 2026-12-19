from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from io import BytesIO
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Report
from ..schemas import Report as ReportResponse, ReportCreate
from ..services.crud import create_record, list_records
from ..services.reports import build_xlsx, financial_summary, report_rows

router = APIRouter()


@router.get("/financial-summary")
def get_financial_summary(db: Session = Depends(get_db)):
    return financial_summary(db)


@router.get("/excel")
def download_excel(
    reportType: str = Query(..., description="Tipo de reporte: loans o transactions"),
    db: Session = Depends(get_db),
):
    try:
        headers, rows = report_rows(db, reportType)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    workbook = build_xlsx(headers, rows)
    return StreamingResponse(
        BytesIO(workbook),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{reportType}.xlsx"'},
    )


@router.post("/", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(report: ReportCreate, db: Session = Depends(get_db)):
    return create_record(db, Report, report.dict())


@router.get("/", response_model=list[ReportResponse])
def get_reports(db: Session = Depends(get_db)):
    return list_records(db, Report)
