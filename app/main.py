from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.security import SecurityHeadersMiddleware

app = FastAPI(title="Financial Data Quality Engine", version="0.2.0")
app.add_middleware(SecurityHeadersMiddleware)
app.include_router(router)
app.mount("/ui", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="ui")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/ui/")

