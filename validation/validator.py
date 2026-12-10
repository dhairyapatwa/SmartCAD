
from geometry.collision import check_collision
from geometry.calculations import distance_between_components


def validate_assembly(components, min_clearance=2.0):
    """
    Validate all components in an assembly.

    Checks:
    1. Invalid dimensions
    2. Duplicate component IDs
    3. Component collisions
    4. Insufficient clearance

    Returns a dictionary containing validation results.
    """

    issues = []

    # Check minimum clearance input
    if min_clearance < 0:
        raise ValueError("Minimum clearance cannot be negative.")

    # Step 1: Check individual components
    valid_components = []

    seen_ids = set()

    for component in components:

        # Check duplicate IDs
        if component.component_id in seen_ids:
            issues.append({
                "severity": "error",
                "type": "duplicate_id",
                "message": (
                    f"Duplicate component ID: "
                    f"{component.component_id}"
                ),
                "components": [component.name]
            })
        else:
            seen_ids.add(component.component_id)

        # Check dimensions
        if (
            component.length <= 0
            or component.width <= 0
            or component.height <= 0
        ):
            issues.append({
                "severity": "error",
                "type": "invalid_dimensions",
                "message": (
                    f"{component.name} has invalid dimensions."
                ),
                "components": [component.name]
            })
        else:
            valid_components.append(component)

    # Step 2: Check every pair of valid components
    for i in range(len(valid_components)):

        for j in range(i + 1, len(valid_components)):

            component_a = valid_components[i]
            component_b = valid_components[j]

            # Check collision
            if check_collision(component_a, component_b):

                issues.append({
                    "severity": "error",
                    "type": "collision",
                    "message": (
                        f"{component_a.name} and "
                        f"{component_b.name} are overlapping."
                    ),
                    "components": [
                        component_a.name,
                        component_b.name
                    ]
                })

            else:
                # Check minimum clearance
                distance = distance_between_components(
                    component_a,
                    component_b
                )

                if distance < min_clearance:

                    issues.append({
                        "severity": "warning",
                        "type": "low_clearance",
                        "message": (
                            f"{component_a.name} and "
                            f"{component_b.name} have insufficient "
                            f"clearance ({distance:.2f} mm)."
                        ),
                        "components": [
                            component_a.name,
                            component_b.name
                        ]
                    })

    # Step 3: Calculate summary
    errors = sum(
        1 for issue in issues
        if issue["severity"] == "error"
    )

    warnings = sum(
        1 for issue in issues
        if issue["severity"] == "warning"
    )

    return {
        "is_valid": errors == 0,
        "component_count": len(components),
        "total_errors": errors,
        "total_warnings": warnings,
        "issues": issues
    }
