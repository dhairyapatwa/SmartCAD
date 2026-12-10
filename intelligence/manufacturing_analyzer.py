
import math

from intelligence.hole_detector import detect_cylindrical_features
from intelligence.feature_classifier import classify_cylindrical_features


def analyze_manufacturability(
    parsed_data,
    min_feature_size=2.0,
    max_aspect_ratio=20.0,
    min_edge_distance=2.0,
    min_web_thickness=2.0,
    min_hole_diameter=3.0
):
    """
    Preliminary CAD manufacturability screening.

    Checks:
    - Overall part dimensions
    - Aspect ratio
    - Hole-to-edge distance
    - Hole-to-hole material spacing
    - Minimum cylindrical feature diameter
    - Machining orientation
    """

    thresholds = [
        min_feature_size,
        max_aspect_ratio,
        min_edge_distance,
        min_web_thickness,
        min_hole_diameter
    ]

    if any(value <= 0 for value in thresholds):
        raise ValueError("All manufacturing thresholds must be positive.")

    findings = []
    machining_features = []

    severity_counts = {
        "high": 0,
        "medium": 0,
        "low": 0
    }

    def add_finding(part, finding_type, severity, message, evidence, recommendation):
        findings.append({
            "part": part,
            "type": finding_type,
            "severity": severity,
            "message": message,
            "evidence": evidence,
            "recommendation": recommendation
        })

    parts = parsed_data.get("parts", [])

    # -------------------------------------
    # 1. Overall geometry screening
    # -------------------------------------

    for part in parts:

        name = part.get("name", "Unnamed Part")

        dimensions = [
            float(part.get("length", 0)),
            float(part.get("width", 0)),
            float(part.get("height", 0))
        ]

        if not part.get("is_valid", False):

            add_finding(
                name,
                "invalid_geometry",
                "high",
                f"{name} contains invalid CAD geometry.",
                {"geometry_valid": False},
                "Repair and re-export the CAD geometry."
            )
            continue

        if any(dimension <= 0 for dimension in dimensions):

            add_finding(
                name,
                "invalid_dimensions",
                "high",
                f"{name} has invalid dimensions.",
                {"dimensions": dimensions},
                "Review the CAD model dimensions."
            )
            continue

        smallest = min(dimensions)
        largest = max(dimensions)
        aspect_ratio = largest / smallest

        if smallest < min_feature_size:

            add_finding(
                name,
                "thin_overall_geometry",
                "medium",
                f"{name} has a small overall dimension of {smallest:.2f} mm.",
                {
                    "minimum_dimension": round(smallest, 3),
                    "threshold": min_feature_size
                },
                "Review workholding, stiffness and machining stability."
            )

        if aspect_ratio > max_aspect_ratio:

            add_finding(
                name,
                "extreme_aspect_ratio",
                "low",
                f"{name} has an aspect ratio of {aspect_ratio:.2f}.",
                {
                    "aspect_ratio": round(aspect_ratio, 3),
                    "threshold": max_aspect_ratio
                },
                "Review workholding and machining stability."
            )

    # -------------------------------------
    # 2. Detect and classify cylindrical features
    # -------------------------------------

    detected = detect_cylindrical_features(parsed_data)

    classified = classify_cylindrical_features(
        parsed_data,
        detected["features"]
    )

    features = classified["classified_features"]

    hole_candidates = [
        feature for feature in features
        if feature["classification"] == "through_hole_candidate"
    ]

    # -------------------------------------
    # 3. Hole-to-edge distance screening
    # -------------------------------------

    for feature in hole_candidates:

        part = next(
            (
                item for item in parts
                if item.get("name", "Unnamed Part") == feature["part"]
            ),
            None
        )

        if part is None or part.get("shape") is None:
            continue

        bounds = part["shape"].bounding_box()

        minimum = bounds.min
        maximum = bounds.max

        position = feature["axis_position"]
        radius = feature["radius"]
        direction = feature["axis_direction"]

        axis_values = [
            abs(direction["x"]),
            abs(direction["y"]),
            abs(direction["z"])
        ]

        axis = axis_values.index(max(axis_values))

        if axis == 2:
            edge_distances = [
                position["x"] - minimum.X - radius,
                maximum.X - position["x"] - radius,
                position["y"] - minimum.Y - radius,
                maximum.Y - position["y"] - radius
            ]

        elif axis == 0:
            edge_distances = [
                position["y"] - minimum.Y - radius,
                maximum.Y - position["y"] - radius,
                position["z"] - minimum.Z - radius,
                maximum.Z - position["z"] - radius
            ]

        else:
            edge_distances = [
                position["x"] - minimum.X - radius,
                maximum.X - position["x"] - radius,
                position["z"] - minimum.Z - radius,
                maximum.Z - position["z"] - radius
            ]

        edge_distance = min(edge_distances)

        if edge_distance < min_edge_distance:

            add_finding(
                feature["part"],
                "insufficient_hole_edge_distance",
                "medium",
                (
                    f"Hole with diameter {feature['diameter']} mm "
                    f"has an estimated edge margin of "
                    f"{edge_distance:.2f} mm."
                ),
                {
                    "hole_diameter": feature["diameter"],
                    "edge_distance": round(edge_distance, 3),
                    "required_screening_distance": min_edge_distance
                },
                (
                    "Review hole positioning and remaining material "
                    "near the part boundary."
                )
            )

    # -------------------------------------
    # 4. Hole-to-hole material spacing
    # -------------------------------------

    for i, first in enumerate(hole_candidates):

        for second in hole_candidates[i + 1:]:

            if first["part"] != second["part"]:
                continue

            direction_a = first["axis_direction"]
            direction_b = second["axis_direction"]

            alignment = abs(
                direction_a["x"] * direction_b["x"]
                + direction_a["y"] * direction_b["y"]
                + direction_a["z"] * direction_b["z"]
            )

            if alignment < 0.99:
                continue

            p1 = first["axis_position"]
            p2 = second["axis_position"]

            axis = max(
                range(3),
                key=lambda index: abs([
                    direction_a["x"],
                    direction_a["y"],
                    direction_a["z"]
                ][index])
            )

            if axis == 0:
                center_distance = math.sqrt(
                    (p1["y"] - p2["y"]) ** 2
                    + (p1["z"] - p2["z"]) ** 2
                )
            elif axis == 1:
                center_distance = math.sqrt(
                    (p1["x"] - p2["x"]) ** 2
                    + (p1["z"] - p2["z"]) ** 2
                )
            else:
                center_distance = math.sqrt(
                    (p1["x"] - p2["x"]) ** 2
                    + (p1["y"] - p2["y"]) ** 2
                )

            web_thickness = (
                center_distance
                - first["radius"]
                - second["radius"]
            )

            if web_thickness < min_web_thickness:

                add_finding(
                    first["part"],
                    "insufficient_hole_spacing",
                    "medium",
                    (
                        f"Two cylindrical features have an estimated "
                        f"remaining material spacing of "
                        f"{web_thickness:.2f} mm."
                    ),
                    {
                        "feature_a_diameter": first["diameter"],
                        "feature_b_diameter": second["diameter"],
                        "center_distance": round(center_distance, 3),
                        "remaining_material": round(web_thickness, 3),
                        "required_screening_thickness": min_web_thickness
                    },
                    (
                        "Review feature spacing and the structural "
                        "material remaining between the features."
                    )
                )

    # -------------------------------------
    # 5. Minimum cylindrical feature size
    # -------------------------------------

    for feature in features:

        if feature["diameter"] < min_hole_diameter:

            add_finding(
                feature["part"],
                "small_cylindrical_feature",
                "low",
                (
                    f"Cylindrical feature diameter "
                    f"{feature['diameter']} mm is below "
                    f"the screening threshold."
                ),
                {
                    "diameter": feature["diameter"],
                    "minimum_threshold": min_hole_diameter
                },
                (
                    "Review tool diameter, access and machining "
                    "requirements."
                )
            )

    # -------------------------------------
    # 6. Machining orientation information
    # -------------------------------------

    for feature in features:

        direction = feature["axis_direction"]

        axis_values = [
            abs(direction["x"]),
            abs(direction["y"]),
            abs(direction["z"])
        ]

        if max(axis_values) >= 0.99:

            axis_name = ["X", "Y", "Z"][axis_values.index(max(axis_values))]

            orientation = f"{axis_name}-axis"

        else:
            orientation = "Multi-axis"

        machining_features.append({
            "part": feature["part"],
            "diameter": feature["diameter"],
            "classification": feature["classification"],
            "machining_orientation": orientation
        })

    # -------------------------------------
    # 7. Severity summary
    # -------------------------------------

    for finding in findings:
        severity_counts[finding["severity"]] += 1

    if severity_counts["high"] > 0:
        overall_status = "REVIEW REQUIRED"
    elif severity_counts["medium"] > 0:
        overall_status = "CAUTION"
    elif severity_counts["low"] > 0:
        overall_status = "REVIEW"
    else:
        overall_status = "NO SCREENING ISSUES"

    return {
        "total_parts": len(parts),
        "total_findings": len(findings),
        "overall_status": overall_status,
        "severity_counts": severity_counts,
        "findings": findings,
        "machining_features": machining_features,
        "detected_cylindrical_features": len(features),
        "through_hole_candidates": len(hole_candidates)
    }
