"""Seed demo data so the OS isn't empty on first run.

Usage: python -m app.seed
"""

from datetime import datetime, timedelta, timezone

from . import models
from .database import Base, SessionLocal, engine
from .services.scoring import opportunity_score


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.Topic).count() > 0:
            print("Database already seeded — skipping.")
            return

        topics = [
            ("Higgsfield DaVinci Plugin", "product_hunt", 10, 4, 10, 10, 8),
            ("Veo 3.1 Camera Controls", "google", 9, 6, 8, 9, 9),
            ("Kling 2.5 Motion Brush", "x", 7, 5, 7, 8, 7),
            ("Runway Act-Two Performance Capture", "runway", 8, 7, 6, 8, 8),
            ("Midjourney Video V1", "midjourney", 9, 8, 9, 7, 9),
        ]
        for name, source, search, comp, urgency, authority, interest in topics:
            db.add(models.Topic(
                name=name, source=source,
                search_score=search, competition_score=comp, urgency_score=urgency,
                authority_score=authority, interest_score=interest,
                opportunity_score=opportunity_score(search, urgency, authority, interest, comp),
            ))
        db.flush()

        first = db.query(models.Topic).first()
        idea = models.VideoIdea(
            topic_id=first.id,
            title="I Tested the Higgsfield DaVinci Plugin So You Don't Have To",
            video_type="test",
            angle="Result-first stress test: what it nails and where it breaks",
            estimated_length="10 min",
            priority="high",
            status="packaging",
        )
        db.add(idea)

        published = models.Video(
            title="This AI Edits Better Than Me (Full Workflow Test)",
            topic="AI video editing",
            hook="This edit took 4 minutes. It used to take 4 hours.",
            thumbnail_style="face",
            video_type="test",
            published_at=datetime.now(timezone.utc) - timedelta(days=14),
            lessons_learned="Result-first cold open held retention; mid-roll lull at 4:30.",
        )
        older = models.Video(
            title="Why Most AI Video Tools Are Overhyped",
            topic="AI tools",
            hook="I spent $400 testing AI video tools. Most of it was wasted.",
            thumbnail_style="abstract",
            video_type="opinion",
            published_at=datetime.now(timezone.utc) - timedelta(days=30),
            lessons_learned="Opinion framing underperformed search-led titles.",
        )
        db.add_all([published, older])
        db.flush()

        db.add_all([
            models.AnalyticsSnapshot(
                video_id=published.id, views=48200, ctr=7.8, retention=52.0,
                avd_seconds=312, subscribers_gained=910, likes=2900, comments=410, shares=520,
                traffic_sources={"search": 21000, "browse": 15000, "suggested": 9000},
                search_keywords=["ai video editing", "davinci ai", "ai editor"],
            ),
            models.AnalyticsSnapshot(
                video_id=older.id, views=12400, ctr=4.1, retention=38.0,
                avd_seconds=198, subscribers_gained=140, likes=600, comments=210, shares=80,
                traffic_sources={"browse": 6000, "suggested": 4500, "search": 1900},
                search_keywords=["ai tools overhyped"],
            ),
        ])

        db.add_all([
            models.Asset(name="Tommy Trill Logo (white)", category="logo", tags=["brand"]),
            models.Asset(name="Channel Brand Purple", category="brand_color",
                         meta={"hex": "#7C3AED"}, tags=["brand"]),
            models.Asset(name="Whoosh Pack Vol. 1", category="sfx", tags=["transition"]),
            models.Asset(name="Cinematic Teal LUT", category="lut", tags=["grade"]),
            models.Asset(name="Shock Face Cutout 01", category="face_cutout", tags=["thumbnail"]),
        ])

        db.commit()
        print("Seeded demo data.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
