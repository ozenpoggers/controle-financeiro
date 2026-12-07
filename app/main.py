import json
import logging
from datetime import datetime, timezone
from time import perf_counter

from fastapi import FastAPI
from .database import Base, engine
from .routes.movimentacoes import router as movimentacoes_router
from prometheus_fastapi_instrumentator import Instrumentator

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Controle Financeiro",
    description="API para gerenciamento de receitas e despesas",
    version="1.0.0"
)


class JsonRequestFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname,
                "message": record.getMessage(),
                "method": getattr(record, "method", None),
                "path": getattr(record, "path", None),
                "status": getattr(record, "status", None),
                "duration_ms": getattr(record, "duration_ms", None),
            },
            ensure_ascii=False,
        )


request_logger = logging.getLogger("app.request")
request_logger.setLevel(logging.INFO)
request_logger.propagate = False
if not request_logger.handlers:
    log_handler = logging.StreamHandler()
    log_handler.setFormatter(JsonRequestFormatter())
    request_logger.addHandler(log_handler)


@app.middleware("http")
async def log_request(request, call_next):
    started_at = perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        request_logger.info(
            "HTTP request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": status_code,
                "duration_ms": round((perf_counter() - started_at) * 1000, 2),
            },
        )


app.include_router(movimentacoes_router)

Instrumentator(excluded_handlers=["/metrics", "/health"]).instrument(app).expose(
    app, include_in_schema=False
)


@app.get("/")
def inicio():
    return {"mensagem": "API Controle Financeiro funcionando!"}


@app.get("/health")
def health():
    return {"status": "ok"}
