"""Container entry point with same-origin static assets."""

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .main import factory

app = factory()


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
    return FileResponse("public/index.html")


app.mount("/", StaticFiles(directory="public", html=True), name="web")
