from io import BytesIO
from typing import Iterable
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

from sqlalchemy.orm import Session

from ..models import Loan, Transaction
from .crud import list_records
from .loans import outstanding_balance


def financial_summary(db: Session) -> dict[str, float]:
    loans = list_records(db, Loan)
    return {
        "totalLoans": round(sum(loan.amount for loan in loans), 2),
        "totalDebts": round(sum(outstanding_balance(db, loan) for loan in loans), 2),
    }


def report_rows(db: Session, report_type: str) -> tuple[list[str], list[list[object]]]:
    if report_type == "loans":
        rows = list_records(db, Loan)
        return (
            ["id", "amount", "interestRate", "duration", "borrowerId", "status", "dueDate"],
            [[row.id, row.amount, row.interest_rate, row.duration, row.borrower_id, row.status, row.due_date] for row in rows],
        )
    if report_type == "transactions":
        rows = list_records(db, Transaction)
        return (
            ["id", "amount", "loanId", "date"],
            [[row.id, row.amount, row.loan_id, row.date] for row in rows],
        )
    raise ValueError("Tipo de reporte no válido. Use 'loans' o 'transactions'.")


def build_xlsx(headers: list[str], rows: Iterable[Iterable[object]]) -> bytes:
    namespace = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ElementTree.register_namespace("", namespace)
    sheet = ElementTree.Element(f"{{{namespace}}}worksheet")
    data = ElementTree.SubElement(sheet, f"{{{namespace}}}sheetData")

    def append_row(row_number: int, values: Iterable[object]) -> None:
        row = ElementTree.SubElement(data, f"{{{namespace}}}row", {"r": str(row_number)})
        for column_number, value in enumerate(values, start=1):
            column = ""
            number = column_number
            while number:
                number, remainder = divmod(number - 1, 26)
                column = chr(65 + remainder) + column
            cell = ElementTree.SubElement(row, f"{{{namespace}}}c", {"r": f"{column}{row_number}"})
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                ElementTree.SubElement(cell, f"{{{namespace}}}v").text = str(value)
            else:
                cell.set("t", "inlineStr")
                inline = ElementTree.SubElement(cell, f"{{{namespace}}}is")
                ElementTree.SubElement(inline, f"{{{namespace}}}t").text = "" if value is None else str(value)

    append_row(1, headers)
    for index, row in enumerate(rows, start=2):
        append_row(index, row)

    workbook = BytesIO()
    with ZipFile(workbook, "w", ZIP_DEFLATED) as archive:
        archive.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '</Types>',
        )
        archive.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>',
        )
        archive.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Reporte" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        archive.writestr(
            "xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '</Relationships>',
        )
        archive.writestr("xl/worksheets/sheet1.xml", ElementTree.tostring(sheet, encoding="utf-8", xml_declaration=True))
    return workbook.getvalue()
