"""Lead scoring rules. Pure functions, no I/O, easy to test."""

from dataclasses import dataclass, field

BUDGET_POINTS = {
    "under_500": 0,
    "500_2000": 10,
    "2000_10000": 20,
    "over_10000": 30,
}

TIMELINE_POINTS = {
    "exploring": 5,
    "3_6_months": 15,
    "1_3_months": 20,
    "this_month": 25,
}

ROLE_POINTS = {
    "influencer": 10,
    "decision_maker": 20,
    "owner": 20,
}

SIZE_POINTS = {
    "1_10": 5,
    "11_50": 10,
    "51_200": 15,
    "200_plus": 15,
}

MAX_SCORE = 100


@dataclass
class LeadScore:
    score: int
    tier: str
    reasons: list[str] = field(default_factory=list)


def score_lead(answers: dict) -> LeadScore:
    """Score a lead from its form answers. Returns a score out of 100 and a tier.

    Expected keys: budget, timeline, role, company_size, need (free text).
    Unknown or missing values score 0 rather than raising, so a partial form still works.
    """
    reasons = []
    score = 0

    budget = BUDGET_POINTS.get(answers.get("budget", ""), 0)
    score += budget
    reasons.append(f"Budget: {answers.get('budget', 'not given')} (+{budget})")

    timeline = TIMELINE_POINTS.get(answers.get("timeline", ""), 0)
    score += timeline
    reasons.append(f"Timeline: {answers.get('timeline', 'not given')} (+{timeline})")

    role = ROLE_POINTS.get(answers.get("role", ""), 0)
    score += role
    reasons.append(f"Role: {answers.get('role', 'not given')} (+{role})")

    size = SIZE_POINTS.get(answers.get("company_size", ""), 0)
    score += size
    reasons.append(f"Company size: {answers.get('company_size', 'not given')} (+{size})")

    # A specific need (more than a few words) suggests a real project, not curiosity.
    need = (answers.get("need") or "").strip()
    need_points = 10 if len(need.split()) >= 8 else 0
    score += need_points
    reasons.append(f"Specific need described: {'yes' if need_points else 'no'} (+{need_points})")

    score = min(score, MAX_SCORE)
    return LeadScore(score=score, tier=tier_for(score), reasons=reasons)


def tier_for(score: int) -> str:
    if score >= 70:
        return "HOT"
    if score >= 40:
        return "WARM"
    return "COLD"
