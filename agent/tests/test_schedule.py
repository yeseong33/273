from schedule_agent.schedule import find_common_slots


def test_full_match_intersection():
    result = find_common_slots(
        participants=["지수", "민호", "서연"],
        candidate_slots=["화 15:00-16:00", "수 10:00-11:00", "목 14:00-15:00"],
        availability={
            "지수": ["화 15:00-16:00", "수 10:00-11:00"],
            "민호": ["화 15:00-16:00", "목 14:00-15:00"],
            "서연": ["화 15:00-16:00"],
        },
    )
    assert result.full_match == ["화 15:00-16:00"]


def test_partial_reports_missing():
    result = find_common_slots(
        participants=["지수", "민호"],
        candidate_slots=["수 10:00-11:00"],
        availability={"지수": ["수 10:00-11:00"], "민호": []},
    )
    assert result.full_match == []
    status = result.per_slot[0]
    assert status.available_people == ["지수"]
    assert status.missing == ["민호"]


def test_name_normalization_ignores_case_and_space():
    result = find_common_slots(
        participants=["Jisoo"],
        candidate_slots=["Tue 15:00"],
        availability={" jisoo ": ["tue 15:00"]},
    )
    assert result.full_match == ["Tue 15:00"]


def test_no_participants_no_full_match():
    result = find_common_slots(
        participants=[],
        candidate_slots=["화 15:00-16:00"],
        availability={},
    )
    assert result.full_match == []
