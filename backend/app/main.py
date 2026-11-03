import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api import auth, scans, trends, export, metrics, admin, assistant

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="ThreatScan AI — Forensic Threat Intelligence API",
    description="""
    ### 🛡️ ThreatScan AI API Documentation
    Enterprise-grade Multi-Channel Zero-Day Scam & Phishing Detection Platform.
    
    * **Direct Data Inspection Links**:
      * 👥 [View All Database Users](http://localhost:8500/admin/users)
      * 🛡️ [View All Database Scans](http://localhost:8500/admin/scans)
      * 📊 [View Database Stats](http://localhost:8500/admin/stats)
    """,
    version="1.0.0",
    docs_url="/docs",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    redirect_slashes=False,
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# ── Standard API Routes (/api/v1/...) ──
app.include_router(auth.router,      prefix=settings.API_V1_STR)
app.include_router(scans.router,     prefix=settings.API_V1_STR)
app.include_router(trends.router,    prefix=settings.API_V1_STR)
app.include_router(export.router,    prefix=settings.API_V1_STR)
app.include_router(metrics.router,   prefix=settings.API_V1_STR)
app.include_router(assistant.router, prefix=settings.API_V1_STR)
app.include_router(admin.router,     prefix=settings.API_V1_STR)

# ── Easy Direct Shortcut Routes (/scans, /auth, /admin, /assistant) ──
app.include_router(auth.router,      prefix="")
app.include_router(scans.router,     prefix="")
app.include_router(trends.router,    prefix="")
app.include_router(export.router,    prefix="")
app.include_router(metrics.router,   prefix="")
app.include_router(admin.router,     prefix="")
app.include_router(assistant.router, prefix="")

@app.get("/")
def root():
    return {
        "app": settings.PROJECT_NAME,
        "status": "online",
        "interactive_docs": "http://localhost:8500/docs",
        "easy_inspection_urls": {
            "all_users": "http://localhost:8500/admin/users",
            "all_scans": "http://localhost:8500/admin/scans",
            "db_stats": "http://localhost:8500/admin/stats"
        }
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8500, reload=True)
