from app.scoring import score_lead, tier_for


def test_strongest_lead_is_hot():
    result = score_lead({
        "budget": "over_10000",
        "timeline": "this_month",
        "role": "owner",
        "company_size": "51_200",
        "need": "We need a support agent that answers order questions and escalates refunds to our team.",
    })
    assert result.score == 100
    assert result.tier == "HOT"


def test_empty_answers_are_cold_and_do_not_raise():
    result = score_lead({})
    assert result.score == 0
    assert result.tier == "COLD"


def test_unknown_values_score_zero():
    result = score_lead({"budget": "lots", "timeline": "soon", "role": "intern"})
    assert result.score == 0


def test_short_need_gets_no_points():
    short = score_lead({"need": "help me"})
    long = score_lead({"need": "We want a chatbot for our store that answers shipping questions"})
    assert short.score == 0
    assert long.score == 10


def test_reasons_cover_every_factor():
    result = score_lead({"budget": "500_2000"})
    assert len(result.reasons) == 5
    assert any("Budget: 500_2000 (+10)" in r for r in result.reasons)


def test_tier_boundaries():
    assert tier_for(70) == "HOT"
    assert tier_for(69) == "WARM"
    assert tier_for(40) == "WARM"
    assert tier_for(39) == "COLD"
