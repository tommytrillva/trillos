import os
import sys

os.environ["DATABASE_URL"] = "sqlite:///./test_trillos.db"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.scoring import opportunity_score

client = TestClient(app)


@pytest.fixture(autouse=True, scope="session")
def cleanup():
    yield
    if os.path.exists("test_trillos.db"):
        os.remove("test_trillos.db")


def test_scoring_matches_prd_example():
    # PRD: search 10, urgency 10, authority 10, interest 8, competition 4 -> 92
    assert opportunity_score(search=10, urgency=10, authority=10, interest=8, competition=4) == 92.0


def test_health():
    assert client.get("/api/health").json()["status"] == "ok"


def test_full_pipeline():
    # Module 1: create a topic
    topic = client.post("/api/topics", json={
        "name": "Test Tool Launch", "search_score": 9, "competition_score": 4,
        "urgency_score": 8, "authority_score": 7, "interest_score": 8,
    }).json()
    assert topic["opportunity_score"] > 0

    # Module 2: generate ideas
    ideas = client.post(f"/api/ideas/generate/{topic['id']}").json()
    assert len(ideas) >= 3
    idea_id = ideas[0]["id"]

    # Module 3: packaging
    package = client.post(f"/api/ideas/{idea_id}/package").json()
    assert len(package["titles"]) == 10
    assert len(package["thumbnail_concepts"]) == 5
    assert len(package["hooks"]) == 3

    # Module 4: script outline
    script = client.post(f"/api/ideas/{idea_id}/script").json()
    assert script["sections"][0]["label"] == "Hook"

    # Module 5: production checklist
    checklist = client.post(f"/api/ideas/{idea_id}/checklist").json()
    phases = {item["phase"] for item in checklist["items"]}
    assert phases == {"recording", "editing", "export"}

    # Module 7: publishing package
    publish = client.post(f"/api/ideas/{idea_id}/publish").json()
    assert publish["x_post"]
    assert publish["linkedin_post"]

    # Module 9: record the published video
    video = client.post("/api/videos", json={
        "idea_id": idea_id, "title": ideas[0]["title"],
        "thumbnail_style": "face", "video_type": "test",
    }).json()

    # Module 8: analytics snapshot
    snap = client.post(f"/api/videos/{video['id']}/snapshots", json={
        "views": 1000, "ctr": 7.2, "retention": 51.0, "subscribers_gained": 25,
    }).json()
    assert snap["ctr"] == 7.2

    # Module 10: creator notes
    note = client.post(f"/api/videos/{video['id']}/notes/generate").json()
    assert note["repeat"]

    # Dashboard rolls everything up
    dash = client.get("/api/dashboard").json()
    assert dash["counts"]["topics"] >= 1
    assert dash["counts"]["published"] >= 1
