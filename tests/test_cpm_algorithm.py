
import pytest
from cpm_algorithm import calculate_cpm


def get_activity(result, name):
    return next(
        activity
        for activity in result["activities"]
        if activity["name"] == name
    )


def test_simple_critical_path():
    activities = [
        {"name": "A", "duration": 3, "predecessors": []},
        {"name": "B", "duration": 2, "predecessors": ["A"]},
        {"name": "C", "duration": 4, "predecessors": ["B"]},
    ]

    result = calculate_cpm(activities)

    assert result["project_duration"] == 9
    assert result["critical_paths"] == [["A", "B", "C"]]

    assert get_activity(result, "A")["ES"] == 0
    assert get_activity(result, "B")["ES"] == 3
    assert get_activity(result, "C")["ES"] == 5


def test_parallel_activities():
    activities = [
        {"name": "A", "duration": 3, "predecessors": []},
        {"name": "B", "duration": 4, "predecessors": []},
        {"name": "C", "duration": 2, "predecessors": ["A", "B"]},
    ]

    result = calculate_cpm(activities)

    assert result["project_duration"] == 6
    assert result["critical_paths"] == [["B", "C"]]

    assert get_activity(result, "A")["TF"] == 1
    assert get_activity(result, "B")["TF"] == 0
    assert get_activity(result, "C")["TF"] == 0


def test_activities_can_be_entered_in_any_order():
    activities = [
        {"name": "C", "duration": 4, "predecessors": ["B"]},
        {"name": "A", "duration": 3, "predecessors": []},
        {"name": "B", "duration": 2, "predecessors": ["A"]},
    ]

    result = calculate_cpm(activities)

    assert result["project_duration"] == 9
    assert result["critical_paths"] == [["A", "B", "C"]]


def test_duplicate_activity():
    activities = [
        {"name": "A", "duration": 3},
        {"name": "A", "duration": 2},
    ]

    with pytest.raises(ValueError, match="Duplicate activity"):
        calculate_cpm(activities)


def test_empty_activity_name():
    activities = [
        {"name": "   ", "duration": 3},
    ]

    with pytest.raises(ValueError, match="Activity name cannot be empty"):
        calculate_cpm(activities)


def test_negative_duration():
    activities = [
        {"name": "A", "duration": -3},
    ]

    with pytest.raises(ValueError, match="Duration cannot be negative"):
        calculate_cpm(activities)


def test_unknown_predecessor():
    activities = [
        {"name": "A", "duration": 3, "predecessors": ["X"]},
    ]

    with pytest.raises(ValueError, match="Unknown predecessor"):
        calculate_cpm(activities)


def test_activity_cannot_depend_on_itself():
    activities = [
        {"name": "A", "duration": 3, "predecessors": ["A"]},
    ]

    with pytest.raises(ValueError, match="cannot depend on itself"):
        calculate_cpm(activities)


def test_circular_dependency():
    activities = [
        {"name": "A", "duration": 3, "predecessors": ["B"]},
        {"name": "B", "duration": 2, "predecessors": ["A"]},
    ]

    with pytest.raises(ValueError, match="Circular dependency"):
        calculate_cpm(activities)


def test_empty_activity_list():
    with pytest.raises(
        ValueError,
        match="At least one activity is required"
    ):
        calculate_cpm([])
