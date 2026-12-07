from fastapi import FastAPI

from app.api import router

app = FastAPI(
    title="MAIMS Inventory API",
    description="REST API for core inventory and reference data.",
    version="0.1.0",
)
app.include_router(router)
