from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.services import router as services_router
from app.routers.auth import router as auth_router
from app.error_handlers import register_error_handlers

app = FastAPI()

register_error_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(services_router)
app.include_router(auth_router)