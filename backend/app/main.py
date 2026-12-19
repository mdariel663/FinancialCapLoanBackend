from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import database
from .controllers import (
    auth_controller,
    collateral_controller,
    loan_controller,
    report_controller,
    support_controller,
    transaction_controller,
    user_controller,
)
from .core.config import get_settings
from . import models  # Register all SQLAlchemy models before creating tables.

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.Base.metadata.create_all(bind=database.engine)
    yield


app = FastAPI(
    title="Sistema de Préstamos API",
    description="API modular para la gestión de usuarios, préstamos, pagos y reportes.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials="*" not in settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_controller.router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(user_controller.router, prefix="/api/users", tags=["Usuarios"])
app.include_router(loan_controller.router, prefix="/api/loans", tags=["Préstamos"])
app.include_router(collateral_controller.router, prefix="/api/collaterals", tags=["Artículos Pignorados"])
app.include_router(transaction_controller.router, prefix="/api/transactions", tags=["Transacciones"])
app.include_router(report_controller.router, prefix="/api/reports", tags=["Reportes"])
app.include_router(support_controller.router, prefix="/api/support", tags=["Soporte"])


@app.get("/health", tags=["Sistema"])
def health_check():
    return {"status": "ok"}
