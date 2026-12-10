
import pytest

from components.component import Component
from validation.validator import validate_assembly


def test_valid_assembly():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 20, 0, 0)

    result = validate_assembly([a, b])

    assert result["is_valid"] is True
    assert result["total_errors"] == 0


def test_collision_detection():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 8, 0, 0)

    result = validate_assembly([a, b])

    assert result["is_valid"] is False
    assert result["total_errors"] == 1
    assert result["issues"][0]["type"] == "collision"


def test_low_clearance():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 11, 0, 0)

    result = validate_assembly([a, b], min_clearance=2)

    assert result["total_warnings"] == 1
    assert result["is_valid"] is True


def test_duplicate_component_id():
    a = Component(1, "A", 10, 5, 4)
    b = Component(1, "B", 5, 5, 4, 20, 0, 0)

    result = validate_assembly([a, b])

    assert result["is_valid"] is False
    assert result["total_errors"] == 1


def test_invalid_dimensions():
    a = Component(1, "A", 10, 5, 4)

    # Simulate an invalid component introduced
    # through later modification.
    a.length = -10

    result = validate_assembly([a])

    assert result["is_valid"] is False
    assert result["issues"][0]["type"] == "invalid_dimensions"


def test_negative_clearance_rejected():
    a = Component(1, "A", 10, 5, 4)

    with pytest.raises(ValueError):
        validate_assembly([a], min_clearance=-1)


def test_empty_assembly():
    result = validate_assembly([])

    assert result["is_valid"] is True
    assert result["component_count"] == 0
