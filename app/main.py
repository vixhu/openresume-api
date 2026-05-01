from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordBearer

from app.api import (
    achievement,
    auth,
    certification,
    education,
    experience,
    portfolio,
    profile,
    project,
    settings,
    skill,
    summary
)

from app.models import users

import os

# ─────────────────────────────────────────────────────────────
# App Initialization
# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="OpenResume API",
    description="Backend Service API for OpenResume",
    version="1.0.0",
    root_path="/"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# ─────────────────────────────────────────────────────────────
# CORS Middleware (MUST BE FIRST)
# ─────────────────────────────────────────────────────────────
origins = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://localhost:8000",
    "https://beta.openresume.pro",
    "https://openresume.pro"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # DO NOT use "*" with credentials=True
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────────
# Static Files (Images, Uploads) with CORS
# ─────────────────────────────────────────────────────────────
class CORSStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        # Add CORS headers for static files
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"
        return response

UPLOAD_PATH = os.path.abspath(os.path.join(os.getcwd(), "uploads"))
app.mount("/uploads", CORSStaticFiles(directory=UPLOAD_PATH), name="uploads")


# ─────────────────────────────────────────────────────────────
# Custom OpenAPI (Bearer Auth)
# ─────────────────────────────────────────────────────────────
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="OpenResume API",
        version="1.0.0",
        description="Backend Service API for OpenResume",
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
        }
    }

    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

#
# ─────────────────────────────────────────────────────────────
# Routers
# ─────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(portfolio.router)
app.include_router(profile.router)
app.include_router(summary.router)
app.include_router(experience.router)
app.include_router(project.router)
app.include_router(education.router)
app.include_router(skill.router)
app.include_router(achievement.router)
app.include_router(certification.router)
app.include_router(settings.router)