
from intelligence.hole_detector import detect_cylindrical_features


def compare_revisions(revision_a, revision_b, tolerance=0.01):
    """
    Compare two imported STEP revisions.

    Compares:
    - Number of extracted solids
    - Overall dimensions
    - Total volume
    - Total surface area
    - Cylindrical feature candidates
    """

    if tolerance <= 0:
        raise ValueError("Tolerance must be positive.")

    parts_a = revision_a.get("parts", [])
    parts_b = revision_b.get("parts", [])

    dimensions_a = revision_a.get("assembly_dimensions", {})
    dimensions_b = revision_b.get("assembly_dimensions", {})

    dimension_changes = {}

    for dimension in ["length", "width", "height"]:

        value_a = float(dimensions_a.get(dimension, 0))
        value_b = float(dimensions_b.get(dimension, 0))

        difference = value_b - value_a

        dimension_changes[dimension] = {
            "revision_a": round(value_a, 4),
            "revision_b": round(value_b, 4),
            "difference": round(difference, 4),
            "changed": abs(difference) > tolerance
        }

    # Compare overall volume and surface area
    volume_a = float(revision_a.get("total_volume", 0))
    volume_b = float(revision_b.get("total_volume", 0))

    area_a = float(revision_a.get("total_surface_area", 0))
    area_b = float(revision_b.get("total_surface_area", 0))

    # Detect cylindrical features in both revisions
    features_a = detect_cylindrical_features(revision_a)["features"]
    features_b = detect_cylindrical_features(revision_b)["features"]

    def feature_key(feature):
        position = feature["axis_position"]
        direction = feature["axis_direction"]

        return (
            feature["part"],
            round(feature["diameter"], 2),
            round(position["x"], 2),
            round(position["y"], 2),
            round(position["z"], 2),
            round(direction["x"], 2),
            round(direction["y"], 2),
            round(direction["z"], 2)
        )

    # Match features using geometric descriptors
    unmatched_b = list(features_b)
    matched_features = []
    removed_features = []

    for feature_a in features_a:

        match_index = None

        for index, feature_b in enumerate(unmatched_b):

            if feature_key(feature_a) == feature_key(feature_b):
                match_index = index
                break

        if match_index is not None:

            feature_b = unmatched_b.pop(match_index)

            matched_features.append({
                "revision_a_diameter": feature_a["diameter"],
                "revision_b_diameter": feature_b["diameter"],
                "part": feature_a["part"]
            })

        else:
            removed_features.append(feature_a)

    added_features = unmatched_b

    # Identify significant changes
    changes = []

    if len(parts_a) != len(parts_b):
        changes.append({
            "type": "component_count_change",
            "revision_a": len(parts_a),
            "revision_b": len(parts_b),
            "message": "The number of extracted solids has changed."
        })

    for name, values in dimension_changes.items():

        if values["changed"]:
            changes.append({
                "type": "dimension_change",
                "dimension": name,
                **values,
                "message": (
                    f"Overall {name} changed by "
                    f"{values['difference']:.4f} mm."
                )
            })

    if abs(volume_b - volume_a) > tolerance:
        changes.append({
            "type": "volume_change",
            "revision_a": round(volume_a, 4),
            "revision_b": round(volume_b, 4),
            "difference": round(volume_b - volume_a, 4),
            "message": "Total assembly volume has changed."
        })

    if abs(area_b - area_a) > tolerance:
        changes.append({
            "type": "surface_area_change",
            "revision_a": round(area_a, 4),
            "revision_b": round(area_b, 4),
            "difference": round(area_b - area_a, 4),
            "message": "Total surface area has changed."
        })

    if added_features:
        changes.append({
            "type": "cylindrical_features_added",
            "count": len(added_features),
            "message": (
                f"{len(added_features)} cylindrical feature "
                "candidate(s) were added."
            )
        })

    if removed_features:
        changes.append({
            "type": "cylindrical_features_removed",
            "count": len(removed_features),
            "message": (
                f"{len(removed_features)} cylindrical feature "
                "candidate(s) were removed."
            )
        })

    return {
        "revision_a": revision_a.get("file_name", "Revision A"),
        "revision_b": revision_b.get("file_name", "Revision B"),
        "component_count": {
            "revision_a": len(parts_a),
            "revision_b": len(parts_b)
        },
        "dimension_changes": dimension_changes,
        "volume_comparison": {
            "revision_a": round(volume_a, 4),
            "revision_b": round(volume_b, 4),
            "difference": round(volume_b - volume_a, 4)
        },
        "surface_area_comparison": {
            "revision_a": round(area_a, 4),
            "revision_b": round(area_b, 4),
            "difference": round(area_b - area_a, 4)
        },
        "feature_comparison": {
            "revision_a_count": len(features_a),
            "revision_b_count": len(features_b),
            "matched": len(matched_features),
            "added": added_features,
            "removed": removed_features
        },
        "total_changes": len(changes),
        "changes": changes,
        "is_identical_by_checked_metrics": len(changes) == 0
    }
