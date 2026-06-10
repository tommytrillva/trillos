"""Modules 3-5 & 7: packaging, script outline, production checklist, and
publishing package for a video idea — the per-idea "studio" surface."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..services import generators

router = APIRouter(prefix="/api/ideas/{idea_id}", tags=["Modules 3-7: Studio"])


def _idea(idea_id: int, db: Session) -> models.VideoIdea:
    idea = db.get(models.VideoIdea, idea_id)
    if not idea:
        raise HTTPException(404, "Idea not found")
    return idea


# ---------- Module 3: Packaging ----------

@router.get("/package", response_model=schemas.PackageOut)
def get_package(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    if not idea.package:
        raise HTTPException(404, "No package generated yet")
    return idea.package


@router.post("/package", response_model=schemas.PackageOut, status_code=201)
def generate_package(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    content = generators.generate_package(idea)
    if idea.package:
        db.delete(idea.package)
        db.flush()
    package = models.Package(idea_id=idea.id, **content.model_dump())
    if idea.status == "idea":
        idea.status = "packaging"
    db.add(package)
    db.commit()
    db.refresh(package)
    return package


# ---------- Module 4: Script Framework ----------

@router.get("/script", response_model=schemas.ScriptOut)
def get_script(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    if not idea.script:
        raise HTTPException(404, "No script outline generated yet")
    return idea.script


@router.post("/script", response_model=schemas.ScriptOut, status_code=201)
def generate_script(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    content = generators.generate_script(idea)
    if idea.script:
        db.delete(idea.script)
        db.flush()
    script = models.ScriptOutline(idea_id=idea.id, **content.model_dump())
    db.add(script)
    db.commit()
    db.refresh(script)
    return script


# ---------- Module 5: Production System ----------

@router.get("/checklist", response_model=schemas.ChecklistOut)
def get_checklist(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    if not idea.checklist:
        raise HTTPException(404, "No checklist created yet")
    return idea.checklist


@router.post("/checklist", response_model=schemas.ChecklistOut, status_code=201)
def create_checklist(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    if idea.checklist:
        db.delete(idea.checklist)
        db.flush()
    checklist = models.ProductionChecklist(idea_id=idea.id, items=generators.generate_checklist())
    db.add(checklist)
    db.commit()
    db.refresh(checklist)
    return checklist


@router.put("/checklist", response_model=schemas.ChecklistOut)
def update_checklist(idea_id: int, payload: schemas.ChecklistUpdate, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    if not idea.checklist:
        raise HTTPException(404, "No checklist created yet")
    idea.checklist.items = [item.model_dump() for item in payload.items]
    db.commit()
    db.refresh(idea.checklist)
    return idea.checklist


# ---------- Module 7: Publishing Engine ----------

@router.get("/publish", response_model=schemas.PublishOut)
def get_publish_package(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    if not idea.publish_package:
        raise HTTPException(404, "No publish package generated yet")
    return idea.publish_package


@router.post("/publish", response_model=schemas.PublishOut, status_code=201)
def generate_publish_package(idea_id: int, db: Session = Depends(get_db)):
    idea = _idea(idea_id, db)
    content = generators.generate_publish(idea, idea.package)
    if idea.publish_package:
        db.delete(idea.publish_package)
        db.flush()
    data = content.model_dump()
    data["chapters"] = [c if isinstance(c, dict) else c for c in data["chapters"]]
    publish = models.PublishPackage(idea_id=idea.id, **data)
    db.add(publish)
    db.commit()
    db.refresh(publish)
    return publish
