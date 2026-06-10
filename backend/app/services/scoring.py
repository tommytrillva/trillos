"""Module 1: Opportunity scoring.

PRD formula (each input on a 1-10 scale):

    base = (search x .35) + (urgency x .25) + (authority x .25) + (interest x .15)

scaled to 0-100, then reduced by a competition penalty of 1.25 points per
competition point. This reproduces the PRD's worked example:
search 10, urgency 10, authority 10, interest 8, competition 4 -> 92/100.
"""

WEIGHTS = {"search": 0.35, "urgency": 0.25, "authority": 0.25, "interest": 0.15}
COMPETITION_PENALTY = 1.25


def opportunity_score(
    search: int,
    urgency: int,
    authority: int,
    interest: int,
    competition: int,
) -> float:
    base = (
        search * WEIGHTS["search"]
        + urgency * WEIGHTS["urgency"]
        + authority * WEIGHTS["authority"]
        + interest * WEIGHTS["interest"]
    ) * 10
    score = base - competition * COMPETITION_PENALTY
    return round(max(0.0, min(100.0, score)), 1)
