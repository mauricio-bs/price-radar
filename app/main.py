from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.routers import auth, watch
from app.tasks.scheduler import scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting PriceRadar application...")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created/verified")
    
    scheduler.start()
    
    yield
    
    print("Shutting down PriceRadar application...")
    scheduler.stop()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(watch.router, prefix=f"{settings.API_V1_STR}", tags=["watch"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to PriceRadar API",
        "version": settings.VERSION,
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
