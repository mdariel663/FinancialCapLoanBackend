# Sistema de Préstamos API

Backend REST para administrar usuarios, préstamos, artículos pignorados, pagos,
reportes y mensajes de soporte. Está construido con FastAPI y SQLAlchemy, con
separación por routers, servicios, modelos y configuración.

## Requisitos

- Python 3.10 o posterior
- pip

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requeriments.txt
cd backend
uvicorn app.main:app --reload
```

La documentación interactiva queda disponible en `http://localhost:8000/docs`;
la especificación OpenAPI JSON en `/openapi.json` y el estado del servicio en
`/health`.

## Configuración

| Variable | Predeterminado | Descripción |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./test.db` | URL de conexión SQLAlchemy |
| `CORS_ORIGINS` | `*` | Orígenes permitidos, separados por comas |

El motor y la fábrica de sesiones son singletons del proceso. Cada solicitud
obtiene y cierra su propia sesión de base de datos. Para producción, configure
un origen CORS explícito y una base de datos persistente.

## Módulos

- `app/controllers`: endpoints y validación HTTP.
- `app/services`: operaciones de dominio, autenticación, saldos y exportación.
- `app/models.py`: entidades SQLAlchemy.
- `app/schemas.py`: contratos de entrada y salida.
- `app/core/config.py`: configuración singleton basada en variables de entorno.

## API

Los endpoints están bajo `/api`: `/auth`, `/users`, `/loans`, `/collaterals`,
`/transactions`, `/reports` y `/support`. La API permite registrar e iniciar
sesión, administrar registros, consultar vencimientos, obtener el resumen
financiero, exportar préstamos o transacciones a XLSX y guardar mensajes de
soporte. Los pagos no pueden superar el saldo total del préstamo.
