from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Topic(Base):
    """Module 1: Trend Radar — a detected opportunity."""

    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    source: Mapped[str] = mapped_column(String(64), default="manual")
    notes: Mapped[str] = mapped_column(Text, default="")

    search_score: Mapped[int] = mapped_column(Integer, default=5)
    competition_score: Mapped[int] = mapped_column(Integer, default=5)
    urgency_score: Mapped[int] = mapped_column(Integer, default=5)
    authority_score: Mapped[int] = mapped_column(Integer, default=5)
    interest_score: Mapped[int] = mapped_column(Integer, default=5)
    opportunity_score: Mapped[float] = mapped_column(Float, default=0.0)

    status: Mapped[str] = mapped_column(String(32), default="new")  # new|evaluating|greenlit|archived
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    ideas: Mapped[list["VideoIdea"]] = relationship(back_populates="topic", cascade="all, delete-orphan")


class VideoIdea(Base):
    """Module 2: Video Idea Engine."""

    __tablename__ = "video_ideas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255))
    video_type: Mapped[str] = mapped_column(String(32), default="test")  # test|tutorial|review|opinion|workflow|podcast|news
    angle: Mapped[str] = mapped_column(Text, default="")
    estimated_length: Mapped[str] = mapped_column(String(16), default="10 min")
    priority: Mapped[str] = mapped_column(String(16), default="medium")  # high|medium|low
    status: Mapped[str] = mapped_column(String(32), default="idea")  # idea|packaging|production|published
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    topic: Mapped[Topic | None] = relationship(back_populates="ideas")
    package: Mapped["Package | None"] = relationship(back_populates="idea", uselist=False, cascade="all, delete-orphan")
    script: Mapped["ScriptOutline | None"] = relationship(back_populates="idea", uselist=False, cascade="all, delete-orphan")
    checklist: Mapped["ProductionChecklist | None"] = relationship(back_populates="idea", uselist=False, cascade="all, delete-orphan")
    publish_package: Mapped["PublishPackage | None"] = relationship(back_populates="idea", uselist=False, cascade="all, delete-orphan")


class Package(Base):
    """Module 3: Packaging Engine — titles, thumbnails, hooks, metadata."""

    __tablename__ = "packages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idea_id: Mapped[int] = mapped_column(ForeignKey("video_ideas.id"), unique=True)
    titles: Mapped[list] = mapped_column(JSON, default=list)            # [{category, text}]
    thumbnail_concepts: Mapped[list] = mapped_column(JSON, default=list)  # [{text, expression, logos, palette, layout, objects}]
    hooks: Mapped[list] = mapped_column(JSON, default=list)             # [str] — result first
    description: Mapped[str] = mapped_column(Text, default="")
    chapters: Mapped[list] = mapped_column(JSON, default=list)          # [{time, label}]
    tags: Mapped[list] = mapped_column(JSON, default=list)              # [str]
    pinned_comment: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    idea: Mapped[VideoIdea] = relationship(back_populates="package")


class ScriptOutline(Base):
    """Module 4: Script Framework — outline sections, never robotic scripts."""

    __tablename__ = "script_outlines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idea_id: Mapped[int] = mapped_column(ForeignKey("video_ideas.id"), unique=True)
    sections: Mapped[list] = mapped_column(JSON, default=list)  # [{time, label, beats: [str]}]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    idea: Mapped[VideoIdea] = relationship(back_populates="script")


class ProductionChecklist(Base):
    """Module 5: Production System — recording / editing / export checklists."""

    __tablename__ = "production_checklists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idea_id: Mapped[int] = mapped_column(ForeignKey("video_ideas.id"), unique=True)
    items: Mapped[list] = mapped_column(JSON, default=list)  # [{phase, label, done}]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    idea: Mapped[VideoIdea] = relationship(back_populates="checklist")


class Asset(Base):
    """Module 6: Asset Library."""

    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(64))  # logo|app_icon|lut|sfx|motion_graphic|thumbnail_template|font|lower_third|intro_stinger|face_cutout|brand_color
    url: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PublishPackage(Base):
    """Module 7: Publishing Engine — full cross-platform upload package."""

    __tablename__ = "publish_packages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idea_id: Mapped[int] = mapped_column(ForeignKey("video_ideas.id"), unique=True)
    youtube_title: Mapped[str] = mapped_column(Text, default="")
    youtube_description: Mapped[str] = mapped_column(Text, default="")
    youtube_tags: Mapped[list] = mapped_column(JSON, default=list)
    chapters: Mapped[list] = mapped_column(JSON, default=list)
    community_post: Mapped[str] = mapped_column(Text, default="")
    x_post: Mapped[str] = mapped_column(Text, default="")
    instagram_caption: Mapped[str] = mapped_column(Text, default="")
    tiktok_caption: Mapped[str] = mapped_column(Text, default="")
    threads_post: Mapped[str] = mapped_column(Text, default="")
    linkedin_post: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    idea: Mapped[VideoIdea] = relationship(back_populates="publish_package")


class Video(Base):
    """Module 9: Knowledge Database — every published video and its metadata."""

    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idea_id: Mapped[int | None] = mapped_column(ForeignKey("video_ideas.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255))
    topic: Mapped[str] = mapped_column(String(255), default="")
    hook: Mapped[str] = mapped_column(Text, default="")
    thumbnail_url: Mapped[str] = mapped_column(Text, default="")
    thumbnail_style: Mapped[str] = mapped_column(String(64), default="")  # face|abstract|tool|comparison
    video_type: Mapped[str] = mapped_column(String(32), default="")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    lessons_learned: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    snapshots: Mapped[list["AnalyticsSnapshot"]] = relationship(back_populates="video", cascade="all, delete-orphan")
    notes: Mapped[list["CreatorNote"]] = relationship(back_populates="video", cascade="all, delete-orphan")


class AnalyticsSnapshot(Base):
    """Module 8: Analytics Engine — point-in-time performance for a video."""

    __tablename__ = "analytics_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id"))
    views: Mapped[int] = mapped_column(Integer, default=0)
    ctr: Mapped[float] = mapped_column(Float, default=0.0)            # %
    retention: Mapped[float] = mapped_column(Float, default=0.0)      # %
    avd_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    subscribers_gained: Mapped[int] = mapped_column(Integer, default=0)
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comments: Mapped[int] = mapped_column(Integer, default=0)
    shares: Mapped[int] = mapped_column(Integer, default=0)
    traffic_sources: Mapped[dict] = mapped_column(JSON, default=dict)  # {source: views}
    search_keywords: Mapped[list] = mapped_column(JSON, default=list)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    video: Mapped[Video] = relationship(back_populates="snapshots")


class CreatorNote(Base):
    """Module 10: Learning Engine — post-upload retrospective notes."""

    __tablename__ = "creator_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    video_id: Mapped[int | None] = mapped_column(ForeignKey("videos.id"), nullable=True)
    what_worked: Mapped[str] = mapped_column(Text, default="")
    what_failed: Mapped[str] = mapped_column(Text, default="")
    repeat: Mapped[str] = mapped_column(Text, default="")
    avoid: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    video: Mapped[Video | None] = relationship(back_populates="notes")
