from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.security import OAuth2PasswordBearer
from app.api import auth, role
from app.models import users


app = FastAPI(
    title="Resume Builder API",
    description="Backend Service API for Resume Builder Application",
    version="1.0.0",
    root_path="/"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")



def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Resume Builder API",
        version="1.0.0",
        description="Backend Service API for Resume Builder Application",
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


origins = [
    "http://localhost:5173",  # React/Vite Dev
    "http://localhost:3000",  # React Dev
    "http://localhost:8000",  # Backend Local
    "https://yourdomain.com"  # Production Frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(role.router)
# app.include_router(users.router, prefix="?/users", tags=["Users"])


