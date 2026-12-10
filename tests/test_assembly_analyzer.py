
import pytest

from build123d import Box, Pos

from cad_import.assembly_analyzer import analyze_assembly


def make_part(name, shape):

    return {
        "name": name,
        "shape": shape
    }


def test_separate_components():

    a = make_part("A", Box(10, 5, 4))
    b = make_part("B", Pos(20, 0, 0) * Box(5, 5, 4))

    result = analyze_assembly({
        "parts": [a, b]
    })

    assert result["collision_count"] == 0
    assert result["is_valid"] is True


def test_overlapping_components():

    a = make_part("A", Box(10, 5, 4))
    b = make_part("B", Pos(3.5, 0, 0) * Box(5, 5, 4))

    result = analyze_assembly({
        "parts": [a, b]
    })

    assert result["collision_count"] == 1
    assert result["is_valid"] is False


def test_touching_components():

    a = make_part("A", Box(10, 5, 4))
    b = make_part("B", Pos(7.5, 0, 0) * Box(5, 5, 4))

    result = analyze_assembly({
        "parts": [a, b]
    })

    assert result["collision_count"] == 0


def test_insufficient_clearance():

    a = make_part("A", Box(10, 5, 4))
    b = make_part("B", Pos(8, 0, 0) * Box(5, 5, 4))

    result = analyze_assembly({
        "parts": [a, b]
    }, min_clearance=2)

    assert result["clearance_warning_count"] == 1


def test_empty_assembly():

    result = analyze_assembly({
        "parts": []
    })

    assert result["total_parts"] == 0
    assert result["collision_count"] == 0
    assert result["is_valid"] is True


def test_negative_clearance():

    with pytest.raises(ValueError):

        analyze_assembly({
            "parts": []
        }, min_clearance=-1)


def test_invalid_shape():

    a = make_part("Invalid", None)

    result = analyze_assembly({
        "parts": [a]
    })

    assert len(result["invalid_parts"]) == 1
    assert result["is_valid"] is False
