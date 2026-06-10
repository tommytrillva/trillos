"""Modules 8-10: analytics tracking, knowledge database, and learning engine."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..services import generators
from ..services.analytics import detect_patterns

router = APIRouter(prefix="/api", tags=["Modules 8-10: Analytics, Knowledge & Learning"])


# ---------- Module 9: Knowledge Database ----------

@router.get("/videos", response_model=list[schemas.VideoOut])
def list_videos(db: Session = Depends(get_db)):
    return db.query(models.Video).order_by(models.Video.created_at.desc()).all()


@router.post("/videos", response_model=schemas.VideoOut, status_code=201)
def create_video(payload: schemas.VideoCreate, db: Session = Depends(get_db)):
    video = models.Video(**payload.model_dump())
    db.add(video)
    if payload.idea_id:
        idea = db.get(models.VideoIdea, payload.idea_id)
        if idea:
            idea.status = "published"
    db.commit()
    db.refresh(video)
    return video


@router.get("/videos/{video_id}", response_model=schemas.VideoOut)
def get_video(video_id: int, db: Session = Depends(get_db)):
    video = db.get(models.Video, video_id)
    if not video:
        raise HTTPException(404, "Video not found")
    return video


@router.delete("/videos/{video_id}", status_code=204)
def delete_video(video_id: int, db: Session = Depends(get_db)):
    video = db.get(models.Video, video_id)
    if not video:
        raise HTTPException(404, "Video not found")
    db.delete(video)
    db.commit()


# ---------- Module 8: Analytics Engine ----------

@router.get("/videos/{video_id}/snapshots", response_model=list[schemas.SnapshotOut])
def list_snapshots(video_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Video, video_id):
        raise HTTPException(404, "Video not found")
    return (
        db.query(models.AnalyticsSnapshot)
        .filter(models.AnalyticsSnapshot.video_id == video_id)
        .order_by(models.AnalyticsSnapshot.captured_at.desc())
        .all()
    )


@router.post("/videos/{video_id}/snapshots", response_model=schemas.SnapshotOut, status_code=201)
def create_snapshot(video_id: int, payload: schemas.SnapshotCreate, db: Session = Depends(get_db)):
    if not db.get(models.Video, video_id):
        raise HTTPException(404, "Video not found")
    snapshot = models.AnalyticsSnapshot(video_id=video_id, **payload.model_dump())
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot


@router.get("/analytics/patterns", response_model=list[schemas.PatternInsight])
def patterns(db: Session = Depends(get_db)):
    """Compare videos across dimensions and surface what outperforms what."""
    return detect_patterns(db)


# ---------- Module 10: Learning Engine ----------

@router.get("/notes", response_model=list[schemas.NoteOut])
def list_notes(db: Session = Depends(get_db)):
    return db.query(models.CreatorNote).order_by(models.CreatorNote.created_at.desc()).all()


@router.post("/notes", response_model=schemas.NoteOut, status_code=201)
def create_note(payload: schemas.NoteCreate, db: Session = Depends(get_db)):
    note = models.CreatorNote(**payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.post("/videos/{video_id}/notes/generate", response_model=schemas.NoteOut, status_code=201)
def generate_notes(video_id: int, db: Session = Depends(get_db)):
    """Generate Creator Notes (what worked / failed / repeat / avoid)."""
    video = db.get(models.Video, video_id)
    if not video:
        raise HTTPException(404, "Video not found")
    latest = max(video.snapshots, key=lambda s: s.captured_at) if video.snapshots else None
    insights = [p.finding for p in detect_patterns(db)]
    content = generators.generate_creator_notes(video, latest, insights)
    note = models.CreatorNote(video_id=video.id, **content.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note
