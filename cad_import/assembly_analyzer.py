
def analyze_assembly(
    parsed_data,
    min_clearance=2.0,
    volume_tolerance=1e-6
):
    """
    Analyze actual CAD solids extracted from a STEP assembly.

    Detects:
    1. Invalid solids
    2. Actual solid-to-solid collisions
    3. Insufficient clearance

    All measurements are in millimetres.
    """

    if min_clearance < 0:
        raise ValueError("Minimum clearance cannot be negative.")

    if volume_tolerance < 0:
        raise ValueError("Volume tolerance cannot be negative.")

    parts = parsed_data.get("parts", [])

    collisions = []
    clearance_warnings = []
    invalid_parts = []

    # Step 1: Validate individual solids
    valid_parts = []

    for part in parts:

        shape = part.get("shape")

        if shape is None or not shape.is_valid:

            invalid_parts.append({
                "part": part["name"],
                "reason": "Invalid or missing CAD geometry"
            })

        else:
            valid_parts.append(part)

    # Step 2: Compare every pair of valid solids
    for i in range(len(valid_parts)):

        for j in range(i + 1, len(valid_parts)):

            part_a = valid_parts[i]
            part_b = valid_parts[j]

            shape_a = part_a["shape"]
            shape_b = part_b["shape"]

            # Fast preliminary check using bounding boxes
            box_a = shape_a.bounding_box()
            box_b = shape_b.bounding_box()

            if not box_a.disjoint(box_b):

                # Exact solid geometry intersection
                intersections = shape_a.intersect(shape_b)

                intersection_volume = sum(
                    max(0.0, float(solid.volume))
                    for solid in intersections
                )

            else:
                intersection_volume = 0.0

            # Step 3: Collision detection
            if intersection_volume > volume_tolerance:

                collisions.append({
                    "part_a": part_a["name"],
                    "part_b": part_b["name"],
                    "intersection_volume": intersection_volume,
                    "severity": "error"
                })

            else:

                # Step 4: Calculate actual minimum distance
                distance = float(
                    shape_a.distance_to(shape_b)
                )

                if distance < min_clearance:

                    clearance_warnings.append({
                        "part_a": part_a["name"],
                        "part_b": part_b["name"],
                        "distance": distance,
                        "severity": "warning"
                    })

    # Step 5: Return analysis results
    return {
        "total_parts": len(parts),

        "valid_parts": len(valid_parts),

        "invalid_parts": invalid_parts,

        "collision_count": len(collisions),

        "clearance_warning_count": len(clearance_warnings),

        "collisions": collisions,

        "clearance_warnings": clearance_warnings,

        "is_valid": (
            len(collisions) == 0
            and len(invalid_parts) == 0
        )
    }
