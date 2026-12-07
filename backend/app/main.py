from fastapi import FastAPI, HTTPException
from app.routers.services import router as services_router
from app.routers.auth import router as auth_router
from app.error_handlers import register_error_handlers
from app.config import get_settings
from fastapi.responses import FileResponse

app = FastAPI(openapi_url="/api/openapi.json",
              docs_url="/api/docs",
              redoc_url="/api/redoc",)

register_error_handlers(app)

app.include_router(services_router, prefix="/api")
app.include_router(auth_router, prefix="/api")

static_dir = get_settings().static_dir

if static_dir:
    root = static_dir.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404)
        file = (root / path).resolve()
        if file.is_file() and file.is_relative_to(root):
            return FileResponse(file)
        return FileResponse(root / "index.html")