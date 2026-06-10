from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import Base, engine
from .routers import assets, dashboard, ideas, knowledge, studio, trends

settings = get_settings()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-powered creator operating system: "
        "Discover → Evaluate → Package → Produce → Publish → Analyze → Learn"
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(trends.router)
app.include_router(ideas.router)
app.include_router(studio.router)
app.include_router(assets.router)
app.include_router(knowledge.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name}
