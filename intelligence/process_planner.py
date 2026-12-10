
def generate_process_plan(
    parsed_data,
    classified_features,
    max_drilling_depth_ratio=8.0,
    min_hole_diameter=3.0
):
    """
    Generate a rule-based machining plan from detected
    cylindrical CAD features.

    Recommendations are preliminary and require
    manufacturing-engineer verification.
    """

    parts = {
        part.get("name", part.get("id", "Unknown")): part
        for part in parsed_data.get("parts", [])
    }

    operations = []
    warnings = []

    for feature in classified_features:

        classification = feature.get("classification", "")
        if classification not in (
            "through_hole_candidate",
            "internal_cylindrical_candidate"
        ):
            continue

        diameter = float(feature.get("diameter", 0))
        depth = float(feature.get("axial_length", 0))
        part_name = feature.get("part", "Unknown part")

        axis = feature.get("axis_direction", {})
        if isinstance(axis, dict):
            orientation = max(
                ("X", "Y", "Z"),
                key=lambda key: abs(float(axis.get(key.lower(), 0)))
            )
        else:
            orientation = "Unknown"

        if diameter <= 0 or depth <= 0:
            warnings.append({
                "part": part_name,
                "message": "Feature dimensions are incomplete. "
                           "Machining recommendation skipped."
            })
            continue

        depth_ratio = depth / diameter

        if diameter < min_hole_diameter:
            warnings.append({
                "part": part_name,
                "message": (
                    f"Small feature diameter ({diameter:.2f} mm). "
                    "Verify tool availability and machining tolerance."
                )
            })

        if depth_ratio > max_drilling_depth_ratio:
            operation = "Deep-hole drilling review"
            warnings.append({
                "part": part_name,
                "message": (
                    f"Depth-to-diameter ratio is {depth_ratio:.2f}. "
                    "Specialized tooling or process review may be required."
                )
            })
        elif diameter >= 20:
            operation = "Boring or drilling, followed by finishing"
        elif diameter >= 6:
            operation = "Drilling; reaming if tighter tolerance is required"
        else:
            operation = "Precision drilling"

        if classification == "through_hole_candidate":
            feature_kind = "Possible through-hole"
        else:
            feature_kind = "Internal cylindrical feature"

        operations.append({
            "part": part_name,
            "feature": feature_kind,
            "diameter_mm": round(diameter, 2),
            "estimated_depth_mm": round(depth, 2),
            "depth_diameter_ratio": round(depth_ratio, 2),
            "orientation": orientation,
            "suggested_operation": operation,
            "confidence": feature.get("confidence", "Heuristic")
        })

    return {
        "total_operations": len(operations),
        "total_warnings": len(warnings),
        "operations": operations,
        "warnings": warnings,
        "limitations": (
            "Preliminary recommendations based on cylindrical "
            "feature candidates. Tool access, material, tolerances, "
            "surface finish and fixturing are not verified."
        )
    }
