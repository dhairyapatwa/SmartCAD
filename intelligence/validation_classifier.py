
def classify_assembly_findings(
    analysis,
    min_clearance=2.0,
    contact_tolerance=1e-6
):
    """
    Convert geometric analysis results into
    structured engineering risk classifications.

    This module does not perform geometry calculations.
    It interprets the evidence produced by assembly_analyzer.py.
    """

    if min_clearance < 0:
        raise ValueError("Minimum clearance cannot be negative.")

    if contact_tolerance < 0:
        raise ValueError("Contact tolerance cannot be negative.")

    findings = []

    # 1. Actual geometric interference
    for collision in analysis.get("collisions", []):

        findings.append({
            "type": "interference",
            "severity": "critical",
            "components": [
                collision["part_a"],
                collision["part_b"]
            ],
            "evidence": {
                "intersection_volume": collision[
                    "intersection_volume"
                ]
            },
            "message": (
                f"{collision['part_a']} and "
                f"{collision['part_b']} have overlapping "
                "solid geometry."
            ),
            "recommendation": (
                "Review the component geometry, positioning "
                "and mating dimensions."
            )
        })

    # 2. Clearance warnings and surface contacts
    for warning in analysis.get("clearance_warnings", []):

        distance = float(warning["distance"])

        components = [
            warning["part_a"],
            warning["part_b"]
        ]

        # A distance close to zero with no detected
        # intersection volume is classified as contact.
        if distance <= contact_tolerance:

            findings.append({
                "type": "surface_contact",
                "severity": "informational",
                "components": components,
                "evidence": {
                    "distance": distance
                },
                "message": (
                    f"{components[0]} and {components[1]} "
                    "appear to be touching without detected "
                    "solid-volume interference."
                ),
                "recommendation": (
                    "Review whether this contact is intentional "
                    "for the assembly design."
                )
            })

        else:

            # Configurable screening threshold.
            # This is a project heuristic, not an industry standard.
            high_risk_threshold = min_clearance * 0.5

            if distance < high_risk_threshold:
                severity = "high"
            else:
                severity = "medium"

            findings.append({
                "type": "insufficient_clearance",
                "severity": severity,
                "components": components,
                "evidence": {
                    "actual_clearance": distance,
                    "required_clearance": min_clearance,
                    "clearance_shortfall": (
                        min_clearance - distance
                    )
                },
                "message": (
                    f"{components[0]} and {components[1]} "
                    f"have only {distance:.3f} mm clearance; "
                    f"the configured minimum is "
                    f"{min_clearance:.3f} mm."
                ),
                "recommendation": (
                    "Review component positioning and mating "
                    "dimensions to achieve the configured "
                    "minimum clearance."
                )
            })

    # 3. Invalid geometry
    for part in analysis.get("invalid_parts", []):

        findings.append({
            "type": "geometry_integrity",
            "severity": "high",
            "components": [part["part"]],
            "evidence": {
                "reason": part["reason"]
            },
            "message": (
                f"{part['part']} contains invalid or missing "
                "CAD geometry."
            ),
            "recommendation": (
                "Repair or re-export the component geometry "
                "before relying on downstream analysis."
            )
        })

    # 4. Count findings by severity
    severity_counts = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "informational": 0
    }

    for finding in findings:
        severity_counts[finding["severity"]] += 1

    # 5. Determine overall assembly risk
    if severity_counts["critical"] > 0:
        overall_risk = "critical"

    elif severity_counts["high"] > 0:
        overall_risk = "high"

    elif severity_counts["medium"] > 0:
        overall_risk = "medium"

    elif severity_counts["informational"] > 0:
        overall_risk = "low"

    else:
        overall_risk = "low"

    return {
        "overall_risk": overall_risk,
        "total_findings": len(findings),
        "severity_counts": severity_counts,
        "findings": findings
    }
