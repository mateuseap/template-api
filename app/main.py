import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

from . import db, items, metrics, page

project = json.loads((Path(__file__).parent.parent / "project.json").read_text())


@asynccontextmanager
async def life(_):
    db.migrate()
    yield
    db.close()


app = FastAPI(title=project["title"], description=project["about"], lifespan=life)
app.middleware("http")(metrics.measure)
app.include_router(items.router)


@app.get("/")
def about(request: Request):
    """A page for a browser, JSON for everything else."""
    vary = {"vary": "accept"}
    if "text/html" in request.headers.get("accept", ""):
        return HTMLResponse(page.draw(project, app.openapi()), headers=vary)
    return JSONResponse({"name": project["title"], "about": project["about"], "docs": "/docs"}, headers=vary)


# The cluster asks this every ten seconds, and only sends visitors while the answer is good.
@app.get("/healthz", include_in_schema=False)
def healthy():
    return PlainTextResponse("ok") if db.reachable() else PlainTextResponse("the database does not answer", 503)


# Closed to the outside by the address of the app. Prometheus reads it from inside.
@app.get("/metrics", include_in_schema=False)
def read_metrics():
    return metrics.page()


@app.exception_handler(RequestValidationError)
def refused(_: Request, error: RequestValidationError):
    """One sentence for a person, and the detail for whoever writes the client."""
    detail = [{k: e[k] for k in ("loc", "msg", "type")} for e in error.errors()]
    where = ".".join(str(p) for p in detail[0]["loc"][1:]) or "the body"
    return JSONResponse({"error": f"{where}: {detail[0]['msg']}.", "detail": detail}, 422)
