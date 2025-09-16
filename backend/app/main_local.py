from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth
from .routers import files_local as files
from .config_local import settings
from .database_local import init_db
import os

app = FastAPI(
    title="Excel SaaS MVP",
    description="Process Excel files with AI-powered insights",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create storage directory
os.makedirs("./storage", exist_ok=True)

# Initialize database
@app.on_event("startup")
async def startup_event():
    init_db()

# Include routers
app.include_router(auth.router)
app.include_router(files.router)

@app.get("/")
async def root():
    return {
        "message": "Excel SaaS MVP API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
