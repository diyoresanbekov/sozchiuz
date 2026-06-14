"""
Uzbek NLP System — FastAPI Application Entry Point
====================================================
Asosiy dastur fayli (clean & production-ready)
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router


# ─────────────────────────────────────────────
# FASTAPI APP
# ─────────────────────────────────────────────

app = FastAPI(
    title="Uzbek NLP Processing System",
    description=(
        "O'zbek tilida matnni qayta ishlash tizimi.\n\n"
        "Pipeline modullar:\n"
        "1. Normalizatsiya\n"
        "2. Imlo tekshiruvi\n"
        "3. Tokenizatsiya\n"
        "4. Stop-so'zlarni olib tashlash\n"
        "5. Stemming"
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# ─────────────────────────────────────────────
# CORS CONFIG
# ─────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # productionda cheklang
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

app.include_router(router)


# ─────────────────────────────────────────────
# FRONTEND STATIC SERVING
# ─────────────────────────────────────────────

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

if FRONTEND_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=str(FRONTEND_DIR)),
        name="static",
    )


@app.get("/", include_in_schema=False)
def serve_frontend():
    """Frontend index sahifasi"""
    index_file = FRONTEND_DIR / "index.html"

    if index_file.exists():
        return FileResponse(str(index_file))

    return {
        "message": "Uzbek NLP API ishlamoqda",
        "docs": "/docs"
    }


# ─────────────────────────────────────────────
# STARTUP EVENT
# ─────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    print("\n" + "=" * 60)
    print("🚀 Uzbek NLP System v2.0.0")
    print("─" * 60)
    print("📖 Swagger UI : http://127.0.0.1:8000/docs")
    print("🌐 Frontend   : http://127.0.0.1:8000/")
    print("⚙️  Status     : ACTIVE")
    print("=" * 60 + "\n")