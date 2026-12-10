
def classify_cylindrical_features(
    parsed_data,
    detected_features,
    tolerance=0.2
):
    if tolerance <= 0:
        raise ValueError("Tolerance must be positive.")

    classified = []

    parts_by_name = {
        part.get("name", "Unnamed Part"): part
        for part in parsed_data.get("parts", [])
    }

    for feature in detected_features:

        part = parts_by_name.get(feature["part"])

        if part is None or part.get("shape") is None:
            continue

        bounds = part["shape"].bounding_box()

        minimum = bounds.min
        maximum = bounds.max

        position = feature["axis_position"]
        direction = feature["axis_direction"]
        radius = float(feature["radius"])
        axial_length = float(feature.get("axial_length", 0))

        axis_values = [
            abs(direction["x"]),
            abs(direction["y"]),
            abs(direction["z"])
        ]

        dominant_axis = axis_values.index(max(axis_values))

        result = feature.copy()

        if max(axis_values) < 0.99:
            classification = "unclassified"
            confidence = "low"
            reason = "Cylinder is not aligned with a global axis."

        else:

            if dominant_axis == 0:
                part_length = maximum.X - minimum.X
                touches_boundary = (
                    abs(position["y"] - minimum.Y) <= radius + tolerance
                    or abs(position["y"] - maximum.Y) <= radius + tolerance
                    or abs(position["z"] - minimum.Z) <= radius + tolerance
                    or abs(position["z"] - maximum.Z) <= radius + tolerance
                )

            elif dominant_axis == 1:
                part_length = maximum.Y - minimum.Y
                touches_boundary = (
                    abs(position["x"] - minimum.X) <= radius + tolerance
                    or abs(position["x"] - maximum.X) <= radius + tolerance
                    or abs(position["z"] - minimum.Z) <= radius + tolerance
                    or abs(position["z"] - maximum.Z) <= radius + tolerance
                )

            else:
                part_length = maximum.Z - minimum.Z
                touches_boundary = (
                    abs(position["x"] - minimum.X) <= radius + tolerance
                    or abs(position["x"] - maximum.X) <= radius + tolerance
                    or abs(position["y"] - minimum.Y) <= radius + tolerance
                    or abs(position["y"] - maximum.Y) <= radius + tolerance
                )

            spans_part = (
                part_length > 0
                and abs(axial_length - part_length) <= tolerance
            )

            if touches_boundary:
                classification = "external_cylindrical_surface"
                confidence = "medium"
                reason = "Cylinder lies at or near the external part boundary."

            elif spans_part:
                classification = "through_hole_candidate"
                confidence = "high"
                reason = (
                    "Internal cylindrical surface length approximately "
                    "matches the full part thickness along its axis."
                )

            else:
                classification = "internal_cylindrical_candidate"
                confidence = "medium"
                reason = (
                    "Internal cylindrical surface does not span the "
                    "full overall part dimension. It may be a blind hole "
                    "or another internal cylindrical feature."
                )

        result["classification"] = classification
        result["confidence"] = confidence
        result["reason"] = reason
        result["part_axis_length"] = round(float(part_length), 4) if max(axis_values) >= 0.99 else None

        classified.append(result)

    return {
        "total_features": len(classified),
        "classified_features": classified
    }
