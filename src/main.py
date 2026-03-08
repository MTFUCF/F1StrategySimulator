"""F1 Race Strategy Simulator — Application entry point."""

import logging

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.routes import router
from src.config import API_HOST, API_PORT, LOG_LEVEL

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

app = FastAPI(
    title="F1 Race Strategy Simulator",
    description="Simulate and compare F1 race strategies using real-world data from OpenF1",
    version="0.1.0",
)

# Register API routes
app.include_router(router)

# Serve frontend static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    uvicorn.run("src.main:app", host=API_HOST, port=API_PORT, reload=True)
