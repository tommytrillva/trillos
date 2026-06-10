from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..services.scoring import opportunity_score

router = APIRouter(prefix="/api/topics", tags=["Module 1: Trend Radar"])


def _rescore(topic: models.Topic) -> None:
    topic.opportunity_score = opportunity_score(
        search=topic.search_score,
        urgency=topic.urgency_score,
        authority=topic.authority_score,
        interest=topic.interest_score,
        competition=topic.competition_score,
    )


@router.get("", response_model=list[schemas.TopicOut])
def list_topics(db: Session = Depends(get_db)):
    return (
        db.query(models.Topic)
        .order_by(models.Topic.opportunity_score.desc())
        .all()
    )


@router.post("", response_model=schemas.TopicOut, status_code=201)
def create_topic(payload: schemas.TopicCreate, db: Session = Depends(get_db)):
    topic = models.Topic(**payload.model_dump())
    _rescore(topic)
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


@router.get("/{topic_id}", response_model=schemas.TopicOut)
def get_topic(topic_id: int, db: Session = Depends(get_db)):
    topic = db.get(models.Topic, topic_id)
    if not topic:
        raise HTTPException(404, "Topic not found")
    return topic


@router.patch("/{topic_id}", response_model=schemas.TopicOut)
def update_topic(topic_id: int, payload: schemas.TopicUpdate, db: Session = Depends(get_db)):
    topic = db.get(models.Topic, topic_id)
    if not topic:
        raise HTTPException(404, "Topic not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(topic, key, value)
    _rescore(topic)
    db.commit()
    db.refresh(topic)
    return topic


@router.delete("/{topic_id}", status_code=204)
def delete_topic(topic_id: int, db: Session = Depends(get_db)):
    topic = db.get(models.Topic, topic_id)
    if not topic:
        raise HTTPException(404, "Topic not found")
    db.delete(topic)
    db.commit()
