from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import init_db, close_db
from app.core.config import settings
from app.api.v1 import auth, books, quotes, stats

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting up Book Tracker API...")
    await init_db()
    print("✓ Database initialized")
    yield
    print("🛑 Shutting down...")
    await close_db()
    print("✓ Database connections closed")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["Authentication"])
app.include_router(books.router, prefix=f"{settings.API_V1_PREFIX}/books", tags=["Books"])
app.include_router(quotes.router, prefix=f"{settings.API_V1_PREFIX}/quotes", tags=["Quotes"])
app.include_router(stats.router, prefix=f"{settings.API_V1_PREFIX}/stats", tags=["Statistics"])

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "📚 Welcome to Book Tracker API!",
        "status": "healthy",
        "version": settings.VERSION,
        "docs": "/docs",
        "author": "Built with ❤️ in Kenya"
    }

@app.get("/health", tags=["Root"])
async def health_check():
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "database": "connected"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")