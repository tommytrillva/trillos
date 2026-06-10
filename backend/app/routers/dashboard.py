from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..services.ai import ai_available
from ..services.analytics import detect_patterns

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("")
def dashboard(db: Session = Depends(get_db)):
    topics = db.query(models.Topic).order_by(models.Topic.opportunity_score.desc()).all()
    ideas = db.query(models.VideoIdea).all()
    videos = db.query(models.Video).all()
    return {
        "ai_enabled": ai_available(),
        "counts": {
            "topics": len(topics),
            "ideas": len(ideas),
            "in_production": len([i for i in ideas if i.status == "production"]),
            "published": len(videos),
            "assets": db.query(models.Asset).count(),
            "notes": db.query(models.CreatorNote).count(),
        },
        "top_opportunities": [
            {"id": t.id, "name": t.name, "score": t.opportunity_score, "status": t.status}
            for t in topics[:5]
        ],
        "pipeline": {
            status: len([i for i in ideas if i.status == status])
            for status in ["idea", "packaging", "production", "published"]
        },
        "insights": [p.model_dump() for p in detect_patterns(db)],
    }
