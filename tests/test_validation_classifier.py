
import pytest

from intelligence.validation_classifier import (
    classify_assembly_findings
)


def test_collision_is_critical():

    analysis = {
        "collisions": [
            {
                "part_a": "Shaft",
                "part_b": "Housing",
                "intersection_volume": 125.0
            }
        ]
    }

    result = classify_assembly_findings(analysis)

    assert result["overall_risk"] == "critical"
    assert result["findings"][0]["type"] == "interference"
    assert result["findings"][0]["severity"] == "critical"


def test_zero_distance_is_surface_contact():

    analysis = {
        "clearance_warnings": [
            {
                "part_a": "Base",
                "part_b": "Block",
                "distance": 0.0
            }
        ]
    }

    result = classify_assembly_findings(
        analysis,
        min_clearance=2.0
    )

    assert result["findings"][0]["type"] == "surface_contact"
    assert result["findings"][0]["severity"] == "informational"


def test_small_clearance_is_high_risk():

    analysis = {
        "clearance_warnings": [
            {
                "part_a": "Shaft",
                "part_b": "Bearing",
                "distance": 0.2
            }
        ]
    }

    result = classify_assembly_findings(
        analysis,
        min_clearance=2.0
    )

    assert result["findings"][0]["severity"] == "high"


def test_invalid_geometry_is_high_risk():

    analysis = {
        "invalid_parts": [
            {
                "part": "Housing",
                "reason": "Invalid CAD geometry"
            }
        ]
    }

    result = classify_assembly_findings(analysis)

    assert result["overall_risk"] == "high"
    assert result["findings"][0]["type"] == "geometry_integrity"


def test_sufficient_clearance_has_no_finding():

    analysis = {
        "collisions": [],
        "clearance_warnings": [],
        "invalid_parts": []
    }

    result = classify_assembly_findings(analysis)

    assert result["total_findings"] == 0
    assert result["overall_risk"] == "low"


def test_negative_clearance_is_rejected():

    with pytest.raises(ValueError):
        classify_assembly_findings(
            {},
            min_clearance=-1
        )
