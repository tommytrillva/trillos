from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- Module 1: Trend Radar ----------

class TopicScores(BaseModel):
    search_score: int = Field(5, ge=1, le=10)
    competition_score: int = Field(5, ge=1, le=10)
    urgency_score: int = Field(5, ge=1, le=10)
    authority_score: int = Field(5, ge=1, le=10)
    interest_score: int = Field(5, ge=1, le=10)


class TopicCreate(TopicScores):
    name: str
    source: str = "manual"
    notes: str = ""


class TopicUpdate(BaseModel):
    name: str | None = None
    source: str | None = None
    notes: str | None = None
    status: str | None = None
    search_score: int | None = Field(None, ge=1, le=10)
    competition_score: int | None = Field(None, ge=1, le=10)
    urgency_score: int | None = Field(None, ge=1, le=10)
    authority_score: int | None = Field(None, ge=1, le=10)
    interest_score: int | None = Field(None, ge=1, le=10)


class TopicOut(ORMModel, TopicScores):
    id: int
    name: str
    source: str
    notes: str
    opportunity_score: float
    status: str
    created_at: datetime


# ---------- Module 2: Video Idea Engine ----------

class IdeaCreate(BaseModel):
    topic_id: int | None = None
    title: str
    video_type: str = "test"
    angle: str = ""
    estimated_length: str = "10 min"
    priority: str = "medium"


class IdeaUpdate(BaseModel):
    title: str | None = None
    video_type: str | None = None
    angle: str | None = None
    estimated_length: str | None = None
    priority: str | None = None
    status: str | None = None


class IdeaOut(ORMModel):
    id: int
    topic_id: int | None
    title: str
    video_type: str
    angle: str
    estimated_length: str
    priority: str
    status: str
    created_at: datetime


class GeneratedIdea(BaseModel):
    title: str
    video_type: str
    angle: str
    estimated_length: str
    priority: str


class GeneratedIdeas(BaseModel):
    ideas: list[GeneratedIdea]


# ---------- Module 3: Packaging Engine ----------

class TitleVariant(BaseModel):
    category: str  # search|curiosity|comparison|problem_solution|opinion
    text: str


class ThumbnailConcept(BaseModel):
    text: str
    expression: str
    logos: list[str]
    palette: list[str]
    layout: str
    objects: str


class Chapter(BaseModel):
    time: str
    label: str


class PackageContent(BaseModel):
    titles: list[TitleVariant]
    thumbnail_concepts: list[ThumbnailConcept]
    hooks: list[str]
    description: str
    chapters: list[Chapter]
    tags: list[str]
    pinned_comment: str


class PackageOut(ORMModel):
    id: int
    idea_id: int
    titles: list
    thumbnail_concepts: list
    hooks: list
    description: str
    chapters: list
    tags: list
    pinned_comment: str


# ---------- Module 4: Script Framework ----------

class ScriptSection(BaseModel):
    time: str
    label: str
    beats: list[str]


class ScriptContent(BaseModel):
    sections: list[ScriptSection]


class ScriptOut(ORMModel):
    id: int
    idea_id: int
    sections: list


# ---------- Module 5: Production System ----------

class ChecklistItem(BaseModel):
    phase: str  # recording|editing|export
    label: str
    done: bool = False


class ChecklistOut(ORMModel):
    id: int
    idea_id: int
    items: list


class ChecklistUpdate(BaseModel):
    items: list[ChecklistItem]


# ---------- Module 6: Asset Library ----------

class AssetCreate(BaseModel):
    name: str
    category: str
    url: str = ""
    tags: list[str] = []
    meta: dict = {}


class AssetOut(ORMModel):
    id: int
    name: str
    category: str
    url: str
    tags: list
    meta: dict
    created_at: datetime


# ---------- Module 7: Publishing Engine ----------

class PublishContent(BaseModel):
    youtube_title: str
    youtube_description: str
    youtube_tags: list[str]
    chapters: list[Chapter]
    community_post: str
    x_post: str
    instagram_caption: str
    tiktok_caption: str
    threads_post: str
    linkedin_post: str


class PublishOut(ORMModel):
    id: int
    idea_id: int
    youtube_title: str
    youtube_description: str
    youtube_tags: list
    chapters: list
    community_post: str
    x_post: str
    instagram_caption: str
    tiktok_caption: str
    threads_post: str
    linkedin_post: str


# ---------- Modules 8 & 9: Analytics + Knowledge DB ----------

class VideoCreate(BaseModel):
    idea_id: int | None = None
    title: str
    topic: str = ""
    hook: str = ""
    thumbnail_url: str = ""
    thumbnail_style: str = ""
    video_type: str = ""
    published_at: datetime | None = None
    lessons_learned: str = ""


class VideoOut(ORMModel):
    id: int
    idea_id: int | None
    title: str
    topic: str
    hook: str
    thumbnail_url: str
    thumbnail_style: str
    video_type: str
    published_at: datetime | None
    lessons_learned: str


class SnapshotCreate(BaseModel):
    views: int = 0
    ctr: float = 0.0
    retention: float = 0.0
    avd_seconds: float = 0.0
    subscribers_gained: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    traffic_sources: dict = {}
    search_keywords: list[str] = []


class SnapshotOut(ORMModel, SnapshotCreate):
    id: int
    video_id: int
    captured_at: datetime


class PatternInsight(BaseModel):
    dimension: str
    finding: str
    sample_size: int


# ---------- Module 10: Learning Engine ----------

class NoteCreate(BaseModel):
    video_id: int | None = None
    what_worked: str = ""
    what_failed: str = ""
    repeat: str = ""
    avoid: str = ""


class NoteOut(ORMModel):
    id: int
    video_id: int | None
    what_worked: str
    what_failed: str
    repeat: str
    avoid: str
    created_at: datetime


class CreatorNotesContent(BaseModel):
    what_worked: str
    what_failed: str
    repeat: str
    avoid: str
