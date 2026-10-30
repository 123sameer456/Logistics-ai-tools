"""Sams Logistic AI Tool Hub — FastAPI backend."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import db
from .routers import dashboard, documents, finance, operations, quoting, strategy
from .seed import base as base_seed
from .seed import docs as docs_seed
from .seed import finance as finance_seed
from .seed import ops as ops_seed
from .seed import strategy as strategy_seed


@asynccontextmanager
async def lifespan(_: FastAPI):
    conn = db.get_conn()
    db.init_db(conn)
    base_seed.seed(conn)
    docs_seed.seed(conn)
    ops_seed.seed(conn)
    finance_seed.seed(conn)
    strategy_seed.seed(conn)
    conn.close()
    yield


app = FastAPI(title="Sams Logistic AI Tool Hub", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "Sams Logistic AI Tool Hub"}


app.include_router(quoting.router)
app.include_router(dashboard.router)
app.include_router(documents.router)
app.include_router(operations.router)
app.include_router(finance.router)
app.include_router(strategy.router)
