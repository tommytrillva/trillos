"""Module 8: pattern detection across published videos.

Compares average performance across categorical dimensions (thumbnail style,
video type) using each video's latest analytics snapshot, e.g. "face
thumbnails outperform abstract thumbnails".
"""

from collections import defaultdict

from sqlalchemy.orm import Session

from .. import models, schemas


def _latest_snapshots(db: Session) -> list[tuple[models.Video, models.AnalyticsSnapshot]]:
    pairs = []
    for video in db.query(models.Video).all():
        if video.snapshots:
            latest = max(video.snapshots, key=lambda s: s.captured_at)
            pairs.append((video, latest))
    return pairs


def _compare_dimension(
    pairs: list[tuple[models.Video, models.AnalyticsSnapshot]],
    dimension: str,
    metric: str,
    metric_label: str,
) -> list[schemas.PatternInsight]:
    groups: dict[str, list[float]] = defaultdict(list)
    for video, snap in pairs:
        key = getattr(video, dimension) or ""
        value = getattr(snap, metric)
        if key and value:
            groups[key].append(float(value))

    if len(groups) < 2:
        return []

    averages = {k: sum(v) / len(v) for k, v in groups.items()}
    ranked = sorted(averages.items(), key=lambda kv: kv[1], reverse=True)
    best, worst = ranked[0], ranked[-1]
    if worst[1] == 0:
        return []
    lift = (best[1] - worst[1]) / worst[1] * 100
    return [
        schemas.PatternInsight(
            dimension=dimension,
            finding=(
                f"'{best[0]}' {dimension.replace('_', ' ')}s outperform "
                f"'{worst[0]}' on {metric_label} ({best[1]:.1f} vs {worst[1]:.1f}, +{lift:.0f}%)"
            ),
            sample_size=sum(len(v) for v in groups.values()),
        )
    ]


def detect_patterns(db: Session) -> list[schemas.PatternInsight]:
    pairs = _latest_snapshots(db)
    insights: list[schemas.PatternInsight] = []
    insights += _compare_dimension(pairs, "thumbnail_style", "ctr", "CTR %")
    insights += _compare_dimension(pairs, "video_type", "views", "views")
    insights += _compare_dimension(pairs, "video_type", "retention", "retention %")
    return insights
