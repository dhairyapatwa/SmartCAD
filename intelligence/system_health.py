
from importlib import import_module


REQUIRED_MODULES = {
    "STEP CAD Import": "cad_import.step_parser",
    "Assembly Analysis": "cad_import.assembly_analyzer",
    "3D STEP Viewer": "visualization.step_viewer",
    "Engineering Validation": "intelligence.validation_classifier",
    "CAD Feature Detection": "intelligence.hole_detector",
    "Feature Classification": "intelligence.feature_classifier",
    "Manufacturing Analysis": "intelligence.manufacturing_analyzer",
    "Revision Comparison": "revision.revision_comparator",
    "Engineering Advisor": "intelligence.engineering_advisor",
    "Machining Process Planner": "intelligence.process_planner",
    "Unified PDF Report": "reports.unified_report"
}


def run_system_health_check():
    results = []

    for feature, module_path in REQUIRED_MODULES.items():
        try:
            import_module(module_path)

            results.append({
                "feature": feature,
                "status": "READY",
                "details": "Module imported successfully"
            })

        except Exception as error:
            results.append({
                "feature": feature,
                "status": "ERROR",
                "details": str(error)
            })

    ready_count = sum(
        item["status"] == "READY"
        for item in results
    )

    return {
        "total_modules": len(results),
        "ready_modules": ready_count,
        "failed_modules": len(results) - ready_count,
        "all_ready": ready_count == len(results),
        "results": results
    }
