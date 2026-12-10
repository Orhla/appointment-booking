from fastapi import FastAPI
from app.routers.services import router as services_router
from app.routers.auth import router as auth_router
from app.error_handlers import register_error_handlers

app = FastAPI(openapi_url="/api/openapi.json",
              docs_url="/api/docs",
              redoc_url="/api/redoc",)

register_error_handlers(app)

app.include_router(services_router, prefix="/api")
app.include_router(auth_router, prefix="/api")