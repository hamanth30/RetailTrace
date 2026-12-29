"""Container entry point with same-origin static assets."""

from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .main import factory

app = factory()
dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"


@app.get("/visits/{key}", include_in_schema=False)
@app.get("/login", include_in_schema=False)
@app.get("/management", include_in_schema=False)
@app.get("/field-visits", include_in_schema=False)
@app.get("/visit-history", include_in_schema=False)
@app.get("/beat/saved", include_in_schema=False)
@app.get("/followups", include_in_schema=False)
@app.get("/beat", include_in_schema=False)
@app.get("/outlets/{outlet_code}", include_in_schema=False)
@app.get("/outlets", include_in_schema=False)
def workspace():
    return FileResponse(dist / "index.html")


app.mount("/", StaticFiles(directory=dist, html=True), name="web")
