"""Content generators for Modules 2-7 and 10.

Each generator tries Claude first (structured output) and falls back to
deterministic templates keyed off the topic/idea so the app works without
an API key.
"""

from .. import schemas
from .ai import generate_structured

# ---------- Module 2: Video Idea Engine ----------

IDEA_PROMPT = """Topic opportunity: "{name}"
Notes: {notes}
Opportunity score: {score}/100 (search {search}/10, urgency {urgency}/10, \
authority {authority}/10, interest {interest}/10, competition {competition}/10)

Generate 5 distinct video ideas for this opportunity. For each idea pick:
- video_type: one of test, tutorial, review, opinion, workflow, podcast, news
- angle: a one-sentence framing (e.g. "What creators need to know", \
"Can this replace my workflow?", "Is it worth using?")
- estimated_length: "6 min", "10 min", or "20 min"
- priority: high, medium, or low based on the scores
- title: a working title (not final packaging)"""


def generate_ideas(topic) -> list[schemas.GeneratedIdea]:
    result = generate_structured(
        IDEA_PROMPT.format(
            name=topic.name,
            notes=topic.notes or "n/a",
            score=topic.opportunity_score,
            search=topic.search_score,
            urgency=topic.urgency_score,
            authority=topic.authority_score,
            interest=topic.interest_score,
            competition=topic.competition_score,
        ),
        schemas.GeneratedIdeas,
    )
    if result:
        return result.ideas

    name = topic.name
    high = topic.opportunity_score >= 70
    return [
        schemas.GeneratedIdea(
            title=f"I Tested {name} So You Don't Have To",
            video_type="test",
            angle="Result-first stress test: what it nails and where it breaks",
            estimated_length="10 min",
            priority="high" if high else "medium",
        ),
        schemas.GeneratedIdea(
            title=f"{name}: Complete Beginner Tutorial",
            video_type="tutorial",
            angle="What creators need to know to get from zero to first result",
            estimated_length="20 min",
            priority="high" if high else "medium",
        ),
        schemas.GeneratedIdea(
            title=f"Is {name} Worth It? Honest Review",
            video_type="review",
            angle="Is it worth using — pricing, quality, and real workflow fit",
            estimated_length="10 min",
            priority="medium",
        ),
        schemas.GeneratedIdea(
            title=f"Can {name} Replace My Workflow?",
            video_type="workflow",
            angle="Can this replace my current stack? Side-by-side comparison",
            estimated_length="10 min",
            priority="medium",
        ),
        schemas.GeneratedIdea(
            title=f"{name} Just Changed Everything",
            video_type="news",
            angle="Why this matters right now and who should care",
            estimated_length="6 min",
            priority="high" if topic.urgency_score >= 8 else "low",
        ),
    ]


# ---------- Module 3: Packaging Engine ----------

PACKAGE_PROMPT = """Video idea: "{title}"
Type: {video_type} | Angle: {angle} | Length: {length}

Generate the full YouTube packaging:
- titles: exactly 10 variants — 2 each in categories search, curiosity, \
comparison, problem_solution, opinion
- thumbnail_concepts: exactly 5 concepts, each with overlay text (max 4 words), \
facial expression, tool logos to include, color palette (hex values), layout, \
and object placement
- hooks: exactly 3 spoken hooks, each leading with the RESULT first
- description: SEO-optimized YouTube description (2-3 paragraphs + CTA)
- chapters: timestamped chapters for a {length} video starting at 0:00
- tags: 15-20 SEO tags
- pinned_comment: an engagement-bait pinned comment with a question"""


def generate_package(idea) -> schemas.PackageContent:
    result = generate_structured(
        PACKAGE_PROMPT.format(
            title=idea.title,
            video_type=idea.video_type,
            angle=idea.angle or "n/a",
            length=idea.estimated_length,
        ),
        schemas.PackageContent,
    )
    if result:
        return result

    t = idea.title
    return schemas.PackageContent(
        titles=[
            schemas.TitleVariant(category="search", text=f"{t} — Full Walkthrough (2026)"),
            schemas.TitleVariant(category="search", text=f"How To Use {t} (Step by Step)"),
            schemas.TitleVariant(category="curiosity", text=f"I Wasn't Ready For {t}"),
            schemas.TitleVariant(category="curiosity", text=f"Nobody Is Talking About This: {t}"),
            schemas.TitleVariant(category="comparison", text=f"{t} vs My Current Workflow"),
            schemas.TitleVariant(category="comparison", text=f"{t}: Better Than The Hype?"),
            schemas.TitleVariant(category="problem_solution", text=f"Stop Wasting Hours — {t} Fixes This"),
            schemas.TitleVariant(category="problem_solution", text=f"The {t} Workflow That Saves Me 10 Hours"),
            schemas.TitleVariant(category="opinion", text=f"My Honest Take on {t}"),
            schemas.TitleVariant(category="opinion", text=f"{t} Is Not What You Think"),
        ],
        thumbnail_concepts=[
            schemas.ThumbnailConcept(
                text="THIS CHANGES EVERYTHING", expression="shocked, wide eyes",
                logos=["tool logo"], palette=["#0B0F19", "#7C3AED", "#F8FAFC"],
                layout="face left third, text right, logo bottom-right",
                objects="glowing UI screenshot behind face",
            ),
            schemas.ThumbnailConcept(
                text="WORTH IT?", expression="skeptical raised eyebrow",
                logos=["tool logo"], palette=["#111827", "#F59E0B", "#FFFFFF"],
                layout="face right, big text left, price tag graphic",
                objects="red vs green arrows over result frames",
            ),
            schemas.ThumbnailConcept(
                text="BEFORE / AFTER", expression="pointing at result",
                logos=[], palette=["#0F172A", "#22D3EE", "#F8FAFC"],
                layout="split screen comparison, face small bottom-left",
                objects="before/after render frames split diagonally",
            ),
            schemas.ThumbnailConcept(
                text="10X FASTER", expression="confident smirk",
                logos=["tool logo", "DaVinci Resolve"], palette=["#09090B", "#10B981", "#FAFAFA"],
                layout="face center, speed lines, text top",
                objects="timeline UI with stopwatch overlay",
            ),
            schemas.ThumbnailConcept(
                text="NO ONE TOLD ME", expression="hand on head, disbelief",
                logos=["tool logo"], palette=["#1E1B4B", "#EC4899", "#FFFFFF"],
                layout="face left, oversized text right two lines",
                objects="hidden-feature UI circled in red",
            ),
        ],
        hooks=[
            f"This took me 4 minutes — it used to take 4 hours. Here's exactly how {t.lower()} works.",
            f"I just replaced half my editing stack with one tool. By the end of this video you'll know if {t.lower()} deserves a spot in yours.",
            f"This is the final render. No tweaks, first try. Let me show you what {t.lower()} actually does.",
        ],
        description=(
            f"{t} — tested, broken down, and turned into a real workflow.\n\n"
            "In this video I cover what it does, how it fits a creator pipeline, "
            "what it costs in time and money, and whether it's actually worth using. "
            "Chapters below so you can jump to the part you need.\n\n"
            "Subscribe for weekly AI video + filmmaking workflow breakdowns."
        ),
        chapters=[
            schemas.Chapter(time="0:00", label="The result"),
            schemas.Chapter(time="0:30", label="Why this matters"),
            schemas.Chapter(time="1:30", label="The test"),
            schemas.Chapter(time="3:00", label="Results breakdown"),
            schemas.Chapter(time="5:00", label="Workflow implications"),
            schemas.Chapter(time="7:00", label="Verdict"),
            schemas.Chapter(time="8:00", label="What's next"),
        ],
        tags=[
            "ai video", "generative ai", "ai filmmaking", "ai tools", "creator workflow",
            "video editing", "ai workflow", "content creation", "youtube growth",
            "davinci resolve", "ai news", "tommy trill", t.lower(),
        ],
        pinned_comment=(
            f"Would you actually use {t.lower()} in your workflow — or is this hype? "
            "Drop your current stack below and I'll reply with where it fits. 👇"
        ),
    )


# ---------- Module 4: Script Framework ----------

SCRIPT_PROMPT = """Video idea: "{title}"
Type: {video_type} | Angle: {angle} | Length: {length}

Generate a script OUTLINE (never a word-for-word script). Use the channel's
retention structure with timestamps: Hook (0:00), Why it matters (0:30),
Test (1:30), Results (3:00), Workflow implications (5:00), Verdict (7:00),
Future outlook (8:00) — adjust timestamps to the video length. For each
section give 2-4 talking beats (bullet points, not sentences to read)."""


def generate_script(idea) -> schemas.ScriptContent:
    result = generate_structured(
        SCRIPT_PROMPT.format(
            title=idea.title,
            video_type=idea.video_type,
            angle=idea.angle or "n/a",
            length=idea.estimated_length,
        ),
        schemas.ScriptContent,
    )
    if result:
        return result

    return schemas.ScriptContent(
        sections=[
            schemas.ScriptSection(time="0:00", label="Hook", beats=[
                "Show the final result cold open — no intro",
                "One-line promise: what they'll know by the end",
            ]),
            schemas.ScriptSection(time="0:30", label="Why it matters", beats=[
                "What changed this week / why now",
                "Who this affects (editors, filmmakers, solo creators)",
            ]),
            schemas.ScriptSection(time="1:30", label="Test", beats=[
                "Setup: exact inputs, settings, versions on screen",
                "Run 3 escalating difficulty tests",
                "Capture honest first reactions",
            ]),
            schemas.ScriptSection(time="3:00", label="Results", beats=[
                "Side-by-side comparisons",
                "Call out failures as loudly as wins",
                "Cost / time spent tally",
            ]),
            schemas.ScriptSection(time="5:00", label="Workflow implications", beats=[
                "Where it slots into the current pipeline",
                "What it replaces, what it doesn't",
            ]),
            schemas.ScriptSection(time="7:00", label="Verdict", beats=[
                "Clear recommendation by creator type",
                "Score or keep/skip call",
            ]),
            schemas.ScriptSection(time="8:00", label="Future outlook", beats=[
                "What's coming next for this tool",
                "CTA: subscribe + pinned comment question",
            ]),
        ]
    )


# ---------- Module 5: Production System ----------

PRODUCTION_ITEMS = [
    ("recording", "Talking head — main takes"),
    ("recording", "B-roll — hands, desk, screens, environment"),
    ("recording", "Screen recording — full workflow capture at 4K"),
    ("recording", "Final render export from the tool being tested"),
    ("editing", "Pattern interrupts every 20-40s (zoom, cut, graphic)"),
    ("editing", "Captions pass — styled, error-checked"),
    ("editing", "Punch-in zooms on key moments"),
    ("editing", "Sound design — whooshes, risers, UI clicks, music ducking"),
    ("export", "YouTube master — 4K H.264/H.265"),
    ("export", "Shorts vertical cut — top moment, 9:16"),
    ("export", "TikTok cut — native caption style"),
    ("export", "Instagram Reels cut — square-safe framing"),
]


def generate_checklist() -> list[dict]:
    return [
        {"phase": phase, "label": label, "done": False}
        for phase, label in PRODUCTION_ITEMS
    ]


# ---------- Module 7: Publishing Engine ----------

PUBLISH_PROMPT = """Video: "{title}"
Type: {video_type} | Angle: {angle}
Description draft: {description}

Generate the full cross-platform upload package:
- youtube_title: the single strongest title
- youtube_description: SEO description with CTA
- youtube_tags: 15-20 tags
- chapters: timestamped chapters
- community_post: YouTube community post teasing the video
- x_post: X/Twitter post (under 280 chars, hook-first)
- instagram_caption: IG caption with line breaks + hashtags
- tiktok_caption: short TikTok caption with 3-5 hashtags
- threads_post: conversational Threads post
- linkedin_post: professional-but-personal LinkedIn post about the workflow insight"""


def generate_publish(idea, package) -> schemas.PublishContent:
    description = package.description if package else ""
    result = generate_structured(
        PUBLISH_PROMPT.format(
            title=idea.title,
            video_type=idea.video_type,
            angle=idea.angle or "n/a",
            description=description or "n/a",
        ),
        schemas.PublishContent,
    )
    if result:
        return result

    t = idea.title
    tags = list(package.tags) if package and package.tags else ["ai video", "creator workflow"]
    chapters = (
        [schemas.Chapter(**c) for c in package.chapters]
        if package and package.chapters
        else [schemas.Chapter(time="0:00", label="Intro")]
    )
    return schemas.PublishContent(
        youtube_title=t,
        youtube_description=description or f"{t} — full breakdown and workflow test.",
        youtube_tags=tags,
        chapters=chapters,
        community_post=f"New video dropping: {t}. One result in this test genuinely surprised me — guesses below 👇",
        x_post=f"This took 4 minutes instead of 4 hours.\n\n{t} — full breakdown on the channel now.",
        instagram_caption=f"{t} 🎬\n\nFull test + workflow on YouTube (link in bio).\n\n#aivideo #aifilmmaking #creatorworkflow #genai",
        tiktok_caption=f"{t} — the result at the end is wild #aivideo #aitools #filmmaking",
        threads_post=f"Spent the week testing {t.lower()}. The short version: it's not what I expected. Full video is live — what should I test next?",
        linkedin_post=(
            f"I tested {t.lower()} against my production workflow this week.\n\n"
            "Three takeaways for anyone building video content at scale:\n"
            "1. The time savings are real, but only after setup.\n"
            "2. Quality control still needs a human pass.\n"
            "3. The tools are moving faster than most teams' workflows.\n\n"
            "Full breakdown on the channel."
        ),
    )


# ---------- Module 10: Learning Engine ----------

NOTES_PROMPT = """Published video retrospective.
Title: "{title}"
Metrics: {metrics}
Channel context — recent pattern insights: {insights}

Answer as Creator Notes:
- what_worked: what drove performance
- what_failed: what underperformed and why
- repeat: concrete tactics to repeat next video
- avoid: concrete things to avoid next video"""


def generate_creator_notes(video, latest_snapshot, insights: list[str]) -> schemas.CreatorNotesContent:
    metrics = "no analytics captured yet"
    if latest_snapshot:
        metrics = (
            f"views {latest_snapshot.views}, CTR {latest_snapshot.ctr}%, "
            f"retention {latest_snapshot.retention}%, AVD {latest_snapshot.avd_seconds}s, "
            f"subs gained {latest_snapshot.subscribers_gained}"
        )
    result = generate_structured(
        NOTES_PROMPT.format(
            title=video.title,
            metrics=metrics,
            insights="; ".join(insights) or "none yet",
        ),
        schemas.CreatorNotesContent,
    )
    if result:
        return result

    if latest_snapshot:
        worked, failed = [], []
        if latest_snapshot.ctr >= 6:
            worked.append(f"Thumbnail/title pulled a strong {latest_snapshot.ctr}% CTR")
        elif latest_snapshot.ctr > 0:
            failed.append(f"CTR of {latest_snapshot.ctr}% is below the 6% target — repackage or test new thumbnail")
        if latest_snapshot.retention >= 45:
            worked.append(f"Retention held at {latest_snapshot.retention}% — pacing worked")
        elif latest_snapshot.retention > 0:
            failed.append(f"Retention {latest_snapshot.retention}% — tighten the first 30 seconds and add pattern interrupts")
        return schemas.CreatorNotesContent(
            what_worked="; ".join(worked) or "Not enough data yet",
            what_failed="; ".join(failed) or "Nothing flagged",
            repeat="Keep result-first hooks; capture analytics snapshot at 24h and 7d",
            avoid="Avoid slow intros; avoid publishing without a Shorts cut ready",
        )
    return schemas.CreatorNotesContent(
        what_worked="No analytics snapshot recorded yet",
        what_failed="No analytics snapshot recorded yet",
        repeat="Record a snapshot at 24h, 72h, and 7d to feed the learning loop",
        avoid="Avoid skipping the retrospective — the feedback loop is the moat",
    )
