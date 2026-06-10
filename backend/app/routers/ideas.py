from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..services.generators import generate_ideas

router = APIRouter(prefix="/api/ideas", tags=["Module 2: Video Idea Engine"])


@router.get("", response_model=list[schemas.IdeaOut])
def list_ideas(db: Session = Depends(get_db)):
    return db.query(models.VideoIdea).order_by(models.VideoIdea.created_at.desc()).all()


@router.post("", response_model=schemas.IdeaOut, status_code=201)
def create_idea(payload: schemas.IdeaCreate, db: Session = Depends(get_db)):
    idea = models.VideoIdea(**payload.model_dump())
    db.add(idea)
    db.commit()
    db.refresh(idea)
    return idea


@router.post("/generate/{topic_id}", response_model=list[schemas.IdeaOut], status_code=201)
def generate_from_topic(topic_id: int, db: Session = Depends(get_db)):
    """Generate video ideas (type, angle, length, priority) from a topic."""
    topic = db.get(models.Topic, topic_id)
    if not topic:
        raise HTTPException(404, "Topic not found")
    created = []
    for gen in generate_ideas(topic):
        idea = models.VideoIdea(topic_id=topic.id, **gen.model_dump())
        db.add(idea)
        created.append(idea)
    topic.status = "evaluating" if topic.status == "new" else topic.status
    db.commit()
    for idea in created:
        db.refresh(idea)
    return created


@router.get("/{idea_id}", response_model=schemas.IdeaOut)
def get_idea(idea_id: int, db: Session = Depends(get_db)):
    idea = db.get(models.VideoIdea, idea_id)
    if not idea:
        raise HTTPException(404, "Idea not found")
    return idea


@router.patch("/{idea_id}", response_model=schemas.IdeaOut)
def update_idea(idea_id: int, payload: schemas.IdeaUpdate, db: Session = Depends(get_db)):
    idea = db.get(models.VideoIdea, idea_id)
    if not idea:
        raise HTTPException(404, "Idea not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(idea, key, value)
    db.commit()
    db.refresh(idea)
    return idea


@router.delete("/{idea_id}", status_code=204)
def delete_idea(idea_id: int, db: Session = Depends(get_db)):
    idea = db.get(models.VideoIdea, idea_id)
    if not idea:
        raise HTTPException(404, "Idea not found")
    db.delete(idea)
    db.commit()
