from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.routes import auth, dashboard, cv_model, openai_vision, ai_agent, tracking, medicines


# ─────────────────────────────────────────────
# LIFESPAN (startup / shutdown)
# ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} started")
    yield
    # Shutdown
    await close_mongo_connection()
    print("👋 Server shutting down")


# ─────────────────────────────────────────────
# APP FACTORY
# ─────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## 🩺 SkinCare AI - Skin Disease Detection & Recommendation API

A comprehensive AI-powered skin disease analysis platform with:

- **🔐 Authentication** – Secure JWT-based register/login
- **📊 Dashboard** – User stats, disease distributions, health progress
- **🤖 CV Model Analysis** – Computer vision skin disease detection with medicines & recommendations
- **👁️ Groq Vision** – LLaMA 4 Scout powered skin analysis with detailed AI insights
- **🧠 AI Agent** – Multi-tool LangChain agent for skin-related queries
- **📈 Tracking & History** – Full user data storage, progress tracking over time
- **💊 Medicine Database** – Browse OTC & prescription medicines by disease

### Authentication
All protected endpoints require a Bearer token. Get it from `/auth/login` or `/auth/register`.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# ─────────────────────────────────────────────
# MIDDLEWARE
# ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# ROUTERS
# ─────────────────────────────────────────────
app.include_router(auth.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(cv_model.router, prefix="/api/v1")
app.include_router(openai_vision.router, prefix="/api/v1")
app.include_router(ai_agent.router, prefix="/api/v1")
app.include_router(tracking.router, prefix="/api/v1")
app.include_router(medicines.router, prefix="/api/v1")


# ─────────────────────────────────────────────
# ROOT ENDPOINTS
# ─────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME} API 🩺",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "api_base": "/api/v1",
        "endpoints": {
            "auth": "/api/v1/auth",
            "dashboard": "/api/v1/dashboard",
            "cv_model": "/api/v1/cv-model",
            "groq_vision": "/api/v1/groq-vision",
            "ai_agent": "/api/v1/ai-agent",
            "tracking": "/api/v1/tracking",
            "medicines": "/api/v1/medicines",
        },
    }


@app.get("/health", tags=["Root"])
async def health_check():
    """Health check endpoint for monitoring and deployment."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
    }
