
def generate_engineering_assessment(
    risk_result,
    manufacturing_result,
    revision_result=None
):
    """
    Evidence-based engineering assessment using
    existing Smart CAD analysis outputs.
    """

    findings = []

    risk_findings = risk_result.get("findings", [])
    manufacturing_findings = manufacturing_result.get("findings", [])

    # --------------------------------
    # 1. Collect engineering findings
    # --------------------------------

    for item in risk_findings:

        findings.append({
            "source": "Engineering Validation",
            "issue": item.get("type", "unknown"),
            "severity": item.get("severity", "low"),
            "components": item.get("components", []),
            "evidence": item.get("evidence", {}),
            "explanation": item.get("message", ""),
            "recommendation": item.get(
                "recommendation",
                "Review the affected geometry."
            )
        })

    for item in manufacturing_findings:

        findings.append({
            "source": "Manufacturing Analysis",
            "issue": item.get("type", "unknown"),
            "severity": item.get("severity", "low"),
            "components": [item.get("part", "Unknown part")],
            "evidence": item.get("evidence", {}),
            "explanation": item.get("message", ""),
            "recommendation": item.get(
                "recommendation",
                "Review the manufacturing requirements."
            )
        })

    # --------------------------------
    # 2. Calculate transparent score
    # --------------------------------

    penalties = {
        "critical": 25,
        "high": 15,
        "medium": 8,
        "low": 3,
        "informational": 0
    }

    total_penalty = sum(
        penalties.get(item["severity"].lower(), 0)
        for item in findings
    )

    quality_score = max(0, 100 - total_penalty)

    # --------------------------------
    # 3. Determine engineering status
    # --------------------------------

    if any(item["severity"] == "critical" for item in findings):
        status = "CRITICAL REVIEW REQUIRED"

    elif any(item["severity"] == "high" for item in findings):
        status = "HIGH PRIORITY REVIEW"

    elif any(item["severity"] == "medium" for item in findings):
        status = "ENGINEERING REVIEW ADVISED"

    elif findings:
        status = "MINOR REVIEW ADVISED"

    else:
        status = "NO ISSUES DETECTED BY CURRENT CHECKS"

    # --------------------------------
    # 4. Rank findings by priority
    # --------------------------------

    priority_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3,
        "informational": 4
    }

    findings.sort(
        key=lambda item: priority_order.get(
            item["severity"].lower(), 5
        )
    )

    # --------------------------------
    # 5. Revision impact context
    # --------------------------------

    revision_summary = None

    if revision_result is not None:

        revision_summary = {
            "revision_a": revision_result.get("revision_a"),
            "revision_b": revision_result.get("revision_b"),
            "total_changes": revision_result.get("total_changes", 0),
            "changes": revision_result.get("changes", [])
        }

    # --------------------------------
    # 6. Return engineering assessment
    # --------------------------------

    return {
        "quality_score": quality_score,
        "engineering_status": status,
        "total_findings": len(findings),
        "findings": findings,
        "revision_summary": revision_summary,
        "scoring_method": (
            "100 minus severity-weighted penalties: "
            "Critical 25, High 15, Medium 8, Low 3, "
            "Informational 0."
        )
    }
