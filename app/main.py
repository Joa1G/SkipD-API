import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.instituicao_routes import router as instituicao_router
from app.api.materia_routes import router as materia_router
from app.api.routes import router
from app.api.usuario_routes import router as usuario_router
from app.db.database import Base, engine

load_dotenv()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception:
        logger.exception("Falha ao criar tabelas no startup; a app vai subir mesmo assim.")
    yield


app = FastAPI(title="SkipD API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz", tags=["Health"])
async def healthz():
    return {"status": "ok"}


app.include_router(router, prefix="/api")
app.include_router(instituicao_router, prefix="/api")
app.include_router(usuario_router, prefix="/api")
app.include_router(materia_router, prefix="/api")
