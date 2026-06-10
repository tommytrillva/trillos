from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/api/assets", tags=["Module 6: Asset Library"])

CATEGORIES = [
    "logo", "app_icon", "lut", "sfx", "motion_graphic", "thumbnail_template",
    "font", "lower_third", "intro_stinger", "face_cutout", "brand_color",
]


@router.get("/categories")
def list_categories():
    return CATEGORIES


@router.get("", response_model=list[schemas.AssetOut])
def list_assets(category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Asset)
    if category:
        query = query.filter(models.Asset.category == category)
    return query.order_by(models.Asset.created_at.desc()).all()


@router.post("", response_model=schemas.AssetOut, status_code=201)
def create_asset(payload: schemas.AssetCreate, db: Session = Depends(get_db)):
    asset = models.Asset(**payload.model_dump())
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@router.delete("/{asset_id}", status_code=204)
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(models.Asset, asset_id)
    if not asset:
        raise HTTPException(404, "Asset not found")
    db.delete(asset)
    db.commit()
