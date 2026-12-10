from reports.pdf_report import generate_pdf_report
import streamlit as st

import os
import tempfile

from cad_import.step_parser import parse_step_file
from cad_import.assembly_analyzer import analyze_assembly

from components.component import Component
from validation.validator import validate_assembly
from visualization.viewer import create_3d_figure

from visualization.step_viewer import create_step_figure
from cad_import.assembly_structure import build_assembly_tree

from intelligence.validation_classifier import classify_assembly_findings
from intelligence.manufacturing_analyzer import analyze_manufacturability


from intelligence.hole_detector import detect_cylindrical_features
from intelligence.feature_classifier import classify_cylindrical_features

from revision.revision_comparator import compare_revisions

from intelligence.engineering_advisor import generate_engineering_assessment
from intelligence.process_planner import generate_process_plan


from reports.unified_report import generate_unified_report


from intelligence.system_health import run_system_health_check


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Smart CAD",
    page_icon="⚙️",
    layout="wide"
)


# Smart CAD visual system
st.markdown("""
<style>
:root {
  --sc-bg: #0b1220;
  --sc-panel: #111c2e;
  --sc-line: rgba(148,163,184,.18);
  --sc-blue: #38bdf8;
  --sc-text: #e5edf7;
}
.stApp {
  background:
    radial-gradient(ellipse at 12% 0%, rgba(14,165,233,.10), transparent 34%),
    linear-gradient(180deg, #0b1220 0%, #0e1728 100%);
}
.block-container { padding-top: 1.5rem; max-width: 1500px; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0a1220 0%, #101c30 100%);
  border-right: 1px solid var(--sc-line);
}
[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }
h1, h2, h3 { letter-spacing: -0.035em; }
h1 { font-weight: 800 !important; }
[data-testid="stMetric"] {
  background: linear-gradient(145deg, rgba(17,28,46,.96), rgba(20,39,61,.86));
  border: 1px solid var(--sc-line);
  padding: 16px 18px;
  border-radius: 14px;
  box-shadow: 0 8px 24px rgba(0,0,0,.12);
}
[data-testid="stMetricLabel"] { color: #a8b8cc; }
[data-testid="stMetricValue"] { color: #f3f8ff; }
.stButton > button, .stDownloadButton > button {
  border-radius: 10px;
  border: 1px solid rgba(56,189,248,.35);
  transition: all .18s ease;
  font-weight: 650;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(110deg, #0284c7, #2563eb);
  border: 0;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: #38bdf8;
  transform: translateY(-1px);
  box-shadow: 0 6px 18px rgba(14,165,233,.15);
}
[data-testid="stTabs"] button {
  border-radius: 9px 9px 0 0;
  font-weight: 650;
}
[data-testid="stExpander"] {
  border: 1px solid var(--sc-line);
  border-radius: 12px;
  background: rgba(17,28,46,.55);
}
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {
  border: 1px solid var(--sc-line);
  border-radius: 12px;
  overflow: hidden;
}
hr { border-color: var(--sc-line); }
.sc-hero {
  padding: 22px 26px;
  border-radius: 18px;
  border: 1px solid rgba(56,189,248,.25);
  background: linear-gradient(115deg, rgba(8,47,73,.72), rgba(15,23,42,.94) 58%, rgba(30,41,59,.78));
  margin: 0 0 1.25rem 0;
}
.sc-eyebrow { color: #7dd3fc; font-size: .76rem; font-weight: 800; letter-spacing: .16em; }
.sc-hero-title { color: #f8fafc; font-size: 2.15rem; font-weight: 850; letter-spacing: -.05em; margin: .25rem 0; }
.sc-hero-sub { color: #b8c7d9; font-size: .98rem; }
.sc-step {
  padding: 10px 12px; border: 1px solid var(--sc-line);
  border-radius: 10px; margin: 7px 0; background: rgba(15,23,42,.48);
}
.sc-step-active { border-color: rgba(56,189,248,.7); background: rgba(14,116,144,.18); }
.sc-muted { color: #9fb0c4; font-size: .84rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="sc-hero">
  <div class="sc-eyebrow">ENGINEERING INTELLIGENCE PLATFORM</div>
  <div class="sc-hero-title">SMART CAD</div>
  <div class="sc-hero-sub">From 3D geometry inspection to explainable engineering decisions.</div>
</div>
""", unsafe_allow_html=True)

st.markdown("### Engineering workspace")
st.caption("Integrated CAD inspection • Engineering risk • Manufacturing readiness • Revision intelligence")

# -----------------------------------------
# SESSION STATE
# -----------------------------------------

if "components" not in st.session_state:
    st.session_state.components = []

if "validation_result" not in st.session_state:
    st.session_state.validation_result = None

if "cad_data" not in st.session_state:
    st.session_state.cad_data = None

if "cad_analysis" not in st.session_state:
    st.session_state.cad_analysis = None

if "cad_file_name" not in st.session_state:
    st.session_state.cad_file_name = None


components = st.session_state.components


# -----------------------------------------
# DEMO ASSEMBLY
# -----------------------------------------

def load_demo_assembly():

    st.session_state.components = [
        Component(1, "Base", 20, 10, 2, 0, 0, 0),
        Component(2, "Block A", 5, 5, 5, 2, 2, 2),
        Component(3, "Block B", 5, 5, 5, 5, 2, 2),
        Component(4, "Block C", 5, 5, 5, 25, 0, 0)
    ]

    st.session_state.validation_result = None


# -----------------------------------------
# SIDEBAR
# -----------------------------------------

st.sidebar.title("SMART CAD")
st.sidebar.caption("Engineering Inspection Platform")

st.sidebar.button(
    "Load Demo Assembly",
    on_click=load_demo_assembly,
    use_container_width=True
)

if st.sidebar.button(
    "Clear All Components",
    use_container_width=True
):
    st.session_state.components = []
    st.session_state.validation_result = None
    st.rerun()

st.sidebar.divider()

st.sidebar.info(
    "Inspect geometry, understand engineering risks, "
    "evaluate manufacturing readiness and prepare reports."
)

st.sidebar.divider()
st.sidebar.markdown("### Guided demo workflow")
workflow_steps = [
    ("01", "Import STEP model", st.session_state.get("cad_data") is not None),
    ("02", "Inspect 3D geometry", st.session_state.get("cad_data") is not None),
    ("03", "Run engineering checks", st.session_state.get("cad_analysis") is not None),
    ("04", "Review manufacturing", st.session_state.get("manufacturing_result") is not None),
    ("05", "Generate recommendations", st.session_state.get("engineering_assessment") is not None),
    ("06", "Export engineering report", st.session_state.get("unified_pdf") is not None),
]
completed_steps = sum(1 for _, _, done in workflow_steps if done)
st.sidebar.progress(completed_steps / len(workflow_steps))
st.sidebar.caption(f"{completed_steps} of {len(workflow_steps)} workflow milestones complete")
for number, label, done in workflow_steps:
    mark = "✓" if done else number
    st.sidebar.markdown(
        f"<div class='sc-step {'sc-step-active' if done else ''}'><b>{mark}</b>&nbsp;&nbsp;{label}</div>",
        unsafe_allow_html=True
    )
if st.session_state.get("cad_file_name"):
    st.sidebar.success(f"Active model: {st.session_state.cad_file_name}")
else:
    st.sidebar.info("Start by importing a STEP model in CAD Import.")



# -----------------------------------------
# MAIN TABS
# -----------------------------------------

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Dashboard",
    "Component Manager",
    "3D Workspace",
    "Validation Center",
    "Reports",
    "CAD Import"
])


# =========================================
# TAB 1: DASHBOARD
# =========================================

with tab1:

    st.header("Engineering Command Center")
    st.markdown(
        "Use the guided workflow to move from CAD upload to an evidence-backed engineering report."
    )
    st.info(
        "Recommended demo path: CAD Import → 3D Workspace → Validation Center → Reports."
    )

    result = validate_assembly(components)

    total_components = len(components)
    total_errors = result["total_errors"]
    total_warnings = result["total_warnings"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Components", total_components)
    col2.metric("Valid Assembly", "Yes" if result["is_valid"] else "No")
    col3.metric("Total Errors", total_errors)
    col4.metric("Warnings", total_warnings)

    st.divider()

    if st.session_state.get("cad_data") is not None:
        st.divider()
        st.subheader("Imported CAD model snapshot")
        cad = st.session_state.cad_data
        analysis = st.session_state.get("cad_analysis") or {}
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Extracted solids", cad.get("total_parts", len(cad.get("parts", []))))
        a2.metric("CAD collisions", analysis.get("collision_count", 0))
        a3.metric("Clearance warnings", analysis.get("clearance_warning_count", 0))
        a4.metric("Model volume", f"{cad.get('total_volume', 0):,.1f} mm³")
        st.caption(f"Active STEP file: {st.session_state.get('cad_file_name', 'Uploaded model')}")

    st.subheader("Assembly Overview")

    if components:

        for component in components:
            st.write(
                f"**{component.name}** | "
                f"Dimensions: {component.length} × "
                f"{component.width} × {component.height} mm"
            )

        st.divider()

        st.subheader("Current Validation Status")

        if result["is_valid"]:
            st.success("No critical validation errors detected.")
        else:
            st.error(
                f"Assembly requires attention: "
                f"{total_errors} error(s) detected."
            )

        if total_warnings:
            st.warning(f"{total_warnings} warning(s) detected.")

    else:
        st.info("No components added. Load the demo assembly or create components.")


    # PHASE 10: SYSTEM READINESS

    st.divider()
    st.subheader("Smart CAD — System Readiness")

    if st.button("Run System Health Check"):

        health = run_system_health_check()
        st.session_state.system_health = health

    health = st.session_state.get("system_health")

    if health:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Modules",
            health["total_modules"]
        )

        col2.metric(
            "Ready",
            health["ready_modules"]
        )

        col3.metric(
            "Failed",
            health["failed_modules"]
        )

        if health["all_ready"]:
            st.success("All required Smart CAD modules are ready.")
        else:
            st.warning("Some modules need attention.")

        st.dataframe(
            health["results"],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Run the system health check to inspect module readiness.")

# =========================================
# TAB 2: COMPONENT MANAGER
# =========================================

with tab2:

    st.header("Component Manager")

    st.subheader("Add New Component")

    with st.form("add_component_form"):

        component_id = st.number_input(
            "Component ID",
            min_value=1,
            step=1,
            value=max(
                [c.component_id for c in components],
                default=0
            ) + 1
        )

        name = st.text_input("Component Name")

        st.write("Dimensions (mm)")

        c1, c2, c3 = st.columns(3)

        length = c1.number_input(
            "Length",
            min_value=0.1,
            value=10.0
        )

        width = c2.number_input(
            "Width",
            min_value=0.1,
            value=5.0
        )

        height = c3.number_input(
            "Height",
            min_value=0.1,
            value=4.0
        )

        st.write("Position (mm)")

        p1, p2, p3 = st.columns(3)

        x = p1.number_input("X", value=0.0)
        y = p2.number_input("Y", value=0.0)
        z = p3.number_input("Z", value=0.0)

        add_button = st.form_submit_button(
            "Add Component",
            use_container_width=True
        )

        if add_button:

            if not name.strip():
                st.error("Please enter a component name.")

            else:

                try:

                    new_component = Component(
                        int(component_id),
                        name.strip(),
                        length,
                        width,
                        height,
                        x,
                        y,
                        z
                    )

                    st.session_state.components.append(
                        new_component
                    )

                    st.session_state.validation_result = None

                    st.success(f"{name} added successfully!")
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    st.divider()


    st.subheader("Existing Components")

    if components:

        for index, component in enumerate(components):

            with st.expander(
                f"{component.name} (ID: {component.component_id})"
            ):

                st.write("Dimensions:", component.get_dimensions())
                st.write("Position:", component.get_position())
                st.write("Volume:", component.get_volume(), "mm³")
                st.write(
                    "Surface Area:",
                    component.get_surface_area(),
                    "mm²"
                )

        st.divider()

        st.subheader("Edit or Delete Component")

        selected_index = st.selectbox(
            "Select component",
            options=list(range(len(components))),
            format_func=lambda i: (
                f"{components[i].name} "
                f"(ID: {components[i].component_id})"
            )
        )

        selected = components[selected_index]

        with st.form("edit_component_form"):

            edit_name = st.text_input(
                "Name",
                value=selected.name
            )

            ec1, ec2, ec3 = st.columns(3)

            edit_length = ec1.number_input(
                "Length",
                min_value=0.1,
                value=float(selected.length),
                key="edit_length"
            )

            edit_width = ec2.number_input(
                "Width",
                min_value=0.1,
                value=float(selected.width),
                key="edit_width"
            )

            edit_height = ec3.number_input(
                "Height",
                min_value=0.1,
                value=float(selected.height),
                key="edit_height"
            )

            ep1, ep2, ep3 = st.columns(3)

            edit_x = ep1.number_input(
                "X",
                value=float(selected.x),
                key="edit_x"
            )

            edit_y = ep2.number_input(
                "Y",
                value=float(selected.y),
                key="edit_y"
            )

            edit_z = ep3.number_input(
                "Z",
                value=float(selected.z),
                key="edit_z"
            )

            edit_button = st.form_submit_button(
                "Update Component"
            )

            if edit_button:

                if not edit_name.strip():
                    st.error("Component name cannot be empty.")

                else:

                    try:

                        updated = Component(
                            selected.component_id,
                            edit_name.strip(),
                            edit_length,
                            edit_width,
                            edit_height,
                            edit_x,
                            edit_y,
                            edit_z
                        )

                        st.session_state.components[selected_index] = updated
                        st.session_state.validation_result = None

                        st.success("Component updated!")
                        st.rerun()

                    except ValueError as error:
                        st.error(str(error))

        if st.button("Delete Selected Component", type="secondary"):

            st.session_state.components.pop(selected_index)
            st.session_state.validation_result = None

            st.success("Component deleted!")
            st.rerun()

    else:
        st.info("No components available yet.")



# =========================================
# TAB 3: 3D WORKSPACE
# =========================================

with tab3:

    st.header("3D Assembly Workspace")

    # =====================================
    # IMPORTED STEP ASSEMBLY
    # =====================================

    if st.session_state.cad_data is not None:

        cad_data = st.session_state.cad_data

        st.subheader("Imported CAD Assembly")

        st.caption(
            f"File: {st.session_state.cad_file_name}"
        )

        # Display actual STEP geometry
        fig = create_step_figure(cad_data)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Interactive STEP geometry | "
            "Rotate, zoom and pan using your mouse."
        )

        st.divider()

        # =================================
        # ASSEMBLY EXPLORER
        # =================================

        st.subheader("Assembly Explorer")

        assembly_tree = build_assembly_tree(cad_data)

        st.write(
            f"Assembly: {assembly_tree['name']}"
        )

        st.write(
            f"Total extracted solids: "
            f"{assembly_tree['total_parts']}"
        )

        with st.expander(
            f"📦 {assembly_tree['name']}",
            expanded=True
        ):

            for part in assembly_tree["children"]:

                status = (
                    "Valid"
                    if part["is_valid"]
                    else "Invalid"
                )

                with st.expander(
                    f"Component {part['id']}: {part['name']}"
                ):

                    st.write(
                        f"Geometry status: {status}"
                    )

                    st.write(
                        "Dimensions: "
                        f"{part['dimensions']['length']:.2f} × "
                        f"{part['dimensions']['width']:.2f} × "
                        f"{part['dimensions']['height']:.2f} mm"
                    )

                    st.write(
                        f"Position: {part['position']}"
                    )

                    st.write(
                        f"Volume: {part['volume']:.2f} mm³"
                    )

                    st.write(
                        f"Surface Area: "
                        f"{part['surface_area']:.2f} mm²"
                    )

    # =====================================
    # DEMO ASSEMBLY FALLBACK
    # =====================================

    elif components:

        st.subheader("Demo Assembly")

        fig = create_3d_figure(components)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Green = No detected collision | "
            "Red = Component involved in a collision"
        )

    else:

        st.info(
            "Import a STEP assembly or add components "
            "to display your 3D assembly."
        )




# =========================================
# TAB 4: VALIDATION CENTER
# =========================================

with tab4:

    st.header("Geometry Validation Center")

    # =====================================
    # SECTION 1: MANUAL COMPONENT VALIDATION
    # =====================================

    st.subheader("Manual Assembly Validation")

    min_clearance = st.number_input(
        "Minimum clearance threshold (mm)",
        min_value=0.0,
        value=2.0,
        step=0.5,
        key="manual_min_clearance"
    )

    if st.button("Run Assembly Validation", type="primary"):

        try:
            st.session_state.validation_result = (
                validate_assembly(
                    components,
                    min_clearance=min_clearance
                )
            )

        except ValueError as error:
            st.error(str(error))

    result = st.session_state.validation_result

    if result is not None:

        st.divider()

        c1, c2, c3 = st.columns(3)

        c1.metric("Components", result["component_count"])
        c2.metric("Errors", result["total_errors"])
        c3.metric("Warnings", result["total_warnings"])

        if result["is_valid"]:
            st.success("Assembly passed critical validation checks.")
        else:
            st.error("Assembly has critical errors.")

        st.subheader("Detected Issues")

        if result["issues"]:

            for issue in result["issues"]:

                if issue["severity"] == "error":
                    st.error(issue["message"])
                else:
                    st.warning(issue["message"])

        else:
            st.success("No issues detected.")

    else:
        st.info("Run manual assembly validation to inspect your components.")

    # =====================================
    # SECTION 2: STEP ENGINEERING RISK ANALYSIS
    # =====================================

    st.divider()

    st.subheader("STEP Engineering Risk Analysis")

    if st.session_state.cad_analysis is not None:

        st.caption(
            f"Analysis results for: {st.session_state.cad_file_name}"
        )

        try:

            cad_clearance = st.session_state.get("cad_clearance", 2.0)

            risk_result = classify_assembly_findings(
                st.session_state.cad_analysis,
                min_clearance=cad_clearance
            )

            # Risk overview

            st.markdown("### Engineering Risk Overview")

            r1, r2 = st.columns(2)

            r1.metric(
                "Overall Risk",
                risk_result["overall_risk"].upper()
            )

            r2.metric(
                "Total Findings",
                risk_result["total_findings"]
            )

            # Severity breakdown

            st.markdown("### Risk Classification")

            severity = risk_result["severity_counts"]

            s1, s2, s3, s4, s5 = st.columns(5)

            s1.metric("Critical", severity["critical"])
            s2.metric("High", severity["high"])
            s3.metric("Medium", severity["medium"])
            s4.metric("Low", severity["low"])
            s5.metric("Informational", severity["informational"])

            # Engineering findings

            st.markdown("### Engineering Findings")

            findings = risk_result["findings"]

            if findings:

                for index, finding in enumerate(findings, start=1):

                    level = finding["severity"].upper()

                    with st.expander(
                        f"{index}. {finding['type'].replace('_', ' ').title()} — {level}",
                        expanded=(level in ["CRITICAL", "HIGH"])
                    ):

                        st.write(f"**Finding:** {finding['message']}")

                        st.write(
                            f"**Affected components:** "
                            f"{', '.join(finding['components'])}"
                        )

                        st.write("**Evidence:**")
                        st.json(finding["evidence"])

                        st.write(
                            f"**Recommended action:** "
                            f"{finding['recommendation']}"
                        )

            else:
                st.success(
                    "No engineering risk findings detected in this analysis."
                )

        except (KeyError, TypeError, ValueError) as error:
            st.error(f"Could not classify engineering findings: {error}")

    else:

        st.info(
            "Import and analyze a STEP file in the CAD Import tab "
            "to see engineering risk classifications here."
        )


    # =====================================
    # SECTION 3: MANUFACTURABILITY ANALYSIS
    # =====================================

    st.divider()

    st.subheader("Manufacturability Analysis")

    if st.session_state.cad_data is not None:

        st.caption(
            f"CAD model: {st.session_state.cad_file_name}"
        )

        col1, col2 = st.columns(2)

        with col1:
            min_feature = st.number_input(
                "Minimum overall dimension screening threshold (mm)",
                min_value=0.1,
                value=2.0,
                step=0.5,
                key="manufacturing_min_feature"
            )

        with col2:
            max_ratio = st.number_input(
                "Maximum aspect ratio",
                min_value=1.0,
                value=20.0,
                step=1.0,
                key="manufacturing_max_ratio"
            )
        
        col3, col4 = st.columns(2)

        with col3:
            min_edge = st.number_input(
                "Minimum hole-to-edge distance (mm)",
                min_value=0.1,
                value=2.0,
                step=0.5,
                key="manufacturing_min_edge"
            )

        with col4:
            min_web = st.number_input(
                "Minimum material between holes (mm)",
                min_value=0.1,
                value=2.0,
                step=0.5,
                key="manufacturing_min_web"
            )


        if st.button(
            "Run Manufacturability Analysis",
            type="primary"
        ):

            try:

                st.session_state.manufacturing_result = (
                    analyze_manufacturability(
                        st.session_state.cad_data,
                        min_feature_size=min_feature,
                        max_aspect_ratio=max_ratio,
                        min_edge_distance=min_edge,
                        min_web_thickness=min_web   
                    )
                )

            except ValueError as error:
                st.error(str(error))

        manufacturing_result = st.session_state.get(
            "manufacturing_result"
        )

        if manufacturing_result is not None:

            st.divider()

            st.markdown("### Manufacturing Readiness Screening")

            m1, m2 = st.columns(2)

            m1.metric(
                "Screening Status",
                manufacturing_result["overall_status"]
            )

            m2.metric(
                "Total Findings",
                manufacturing_result["total_findings"]
            )

            counts = manufacturing_result["severity_counts"]

            a, b, c = st.columns(3)

            a.metric("High Risk", counts["high"])
            b.metric("Medium Risk", counts["medium"])
            c.metric("Low Risk", counts["low"])


            st.markdown("### Machining Orientation")

            st.write(
                f"Detected cylindrical features: "
                f"{manufacturing_result['detected_cylindrical_features']}"
            )

            st.write(
                f"Through-hole candidates: "
                f"{manufacturing_result['through_hole_candidates']}"
            )

            for feature in manufacturing_result["machining_features"]:

                st.write(
                    f"**{feature['part']}** | "
                    f"Diameter: {feature['diameter']} mm | "
                    f"Orientation: {feature['machining_orientation']} | "
                    f"Type: {feature['classification'].replace('_', ' ').title()}"
                )


            st.markdown("### Manufacturing Findings")

            if manufacturing_result["findings"]:

                for index, finding in enumerate(
                    manufacturing_result["findings"],
                    start=1
                ):

                    with st.expander(
                        f"{index}. {finding['part']} — "
                        f"{finding['severity'].upper()}"
                    ):

                        st.write(f"**Issue:** {finding['message']}")

                        st.write("**Evidence:**")
                        st.json(finding["evidence"])

                        st.write(
                            f"**Recommendation:** "
                            f"{finding['recommendation']}"
                        )

            else:

                st.success(
                    "No issues detected by the current "
                    "manufacturability screening rules."
                )

    else:

        st.info(
            "Import a STEP file in the CAD Import tab "
            "to run manufacturability analysis."
        )

    
    
    # =====================================
    # SECTION 4: CAD FEATURE DETECTION
    # =====================================

    st.divider()

    st.subheader("CAD Feature Detection")

    if st.session_state.cad_data is not None:

        st.write(
            "Detect and classify cylindrical surfaces "
            "using actual CAD geometry."
        )

        if st.button("Detect and Classify Features"):

            try:

                # Step 1: Detect cylindrical surfaces
                detection = detect_cylindrical_features(
                    st.session_state.cad_data
                )

                # Step 2: Classify detected surfaces
                classification = classify_cylindrical_features(
                    st.session_state.cad_data,
                    detection["features"]
                )

                st.session_state.hole_detection_result = classification

            except Exception as error:

                st.error(f"Feature detection failed: {error}")

    
        # Display results
        feature_result = st.session_state.get(
            "hole_detection_result"
        )

        if feature_result is not None:

            features = feature_result["classified_features"]

            st.divider()

            st.markdown("### Detection Summary")

            st.metric(
                "Total Cylindrical Features",
                feature_result["total_features"]
            )

            st.markdown("### Classified Features")

            if features:

                for index, feature in enumerate(features, start=1):

                    classification_name = (
                        feature["classification"]
                        .replace("_", " ")
                        .title()
                    )

                    with st.expander(
                        f"Feature {index} — {classification_name}"
                    ):

                        st.write(f"**Part:** {feature['part']}")

                        st.write(
                            f"**Diameter:** {feature['diameter']} mm"
                        )

                        st.write(
                            f"**Radius:** {feature['radius']} mm"
                        )

                        st.write(
                            f"**Axial Length:** "
                            f"{feature['axial_length']} mm"
                        )

                        st.write(
                            f"**Classification:** "
                            f"{classification_name}"
                        )

                        st.write(
                            f"**Confidence:** "
                            f"{feature['confidence'].title()}"
                        )

                        st.write(
                            f"**Evidence:** {feature['reason']}"
                        )

                        st.write("**Axis Position:**")
                        st.json(feature["axis_position"])

                        st.write("**Axis Direction:**")
                        st.json(feature["axis_direction"])

                        st.write(
                            f"**Surface Area:** "
                            f"{feature['surface_area']} mm²"
                        )

        

            else:

                st.warning("No cylindrical features were classified.")


    else:

        st.info(
            "Import a STEP file in CAD Import "
            "to start feature detection."
        )



# SECTION 5: AI ENGINEERING ASSESSMENT

st.divider()
st.subheader("AI Engineering Assessment")

st.write(
    "Generate an explainable engineering assessment "
    "using validation and manufacturing analysis results."
)

if st.session_state.get("cad_analysis"):

    if st.button("Generate Engineering Assessment"):

        risk_result = classify_assembly_findings(
            st.session_state.cad_analysis,
            min_clearance=2.0
        )

        manufacturing_result = (
            st.session_state.get("manufacturing_result")
            or {"findings": []}
        )

        revision_result = st.session_state.get("revision_result")

        assessment = generate_engineering_assessment(
            risk_result,
            manufacturing_result,
            revision_result
        )

        st.session_state.engineering_assessment = assessment

    assessment = st.session_state.get("engineering_assessment")

    if assessment:

        st.metric(
            "Engineering Quality Score",
            f"{assessment['quality_score']}/100"
        )

        st.subheader(assessment["engineering_status"])

        st.write(
            f"Total Engineering Findings: "
            f"{assessment['total_findings']}"
        )

        st.caption(assessment["scoring_method"])

        for index, finding in enumerate(assessment["findings"], 1):

            with st.expander(
                f"{index}. {finding['issue']} — "
                f"{finding['severity'].upper()}"
            ):

                st.write("**Source:**", finding["source"])
                st.write("**Components:**", finding["components"])
                st.write("**Explanation:**", finding["explanation"])
                st.write("**Evidence:**", finding["evidence"])
                st.write(
                    "**Recommended Action:**",
                    finding["recommendation"]
                )

        if assessment["revision_summary"]:
            st.subheader("Revision Impact")
            st.json(assessment["revision_summary"])

else:
    st.info("Import a STEP assembly first to generate an assessment.")


# SECTION 6: AUTOMATED MACHINING PROCESS PLANNER

st.divider()
st.subheader("Automated Machining Process Planner")

st.write(
    "Generate preliminary machining operations from "
    "the cylindrical features detected in your STEP model."
)

if st.session_state.get("cad_data"):

    if st.button("Generate Machining Plan"):

        detection = detect_cylindrical_features(
            st.session_state.cad_data
        )

        classification = classify_cylindrical_features(
            st.session_state.cad_data,
            detection["features"]
        )

        classified_features = (
            classification.get(
                "features",
                classification.get("classified_features", [])
            )
            if isinstance(classification, dict)
            else classification
        )

        plan = generate_process_plan(
            st.session_state.cad_data,
            classified_features
        )

        st.session_state.process_plan = plan

    plan = st.session_state.get("process_plan")

    if plan:

        st.metric("Suggested Operations", plan["total_operations"])
        st.metric("Manufacturing Warnings", plan["total_warnings"])

        if plan["operations"]:
            st.subheader("Recommended Machining Operations")
            st.dataframe(
                plan["operations"],
                use_container_width=True
            )

        if plan["warnings"]:
            st.subheader("Manufacturing Warnings")

            for warning in plan["warnings"]:
                st.warning(
                    f"{warning['part']}: {warning['message']}"
                )

        st.info(plan["limitations"])

else:
    st.info("Import a STEP assembly first.")


# =========================================
# TAB 5: REPORTS
# =========================================

with tab5:

    st.header("Inspection Reports")

    if components:

        st.write(
            "Generate a downloadable PDF report "
            "for your current assembly."
        )

        # Run fresh validation for the report
        report_result = validate_assembly(
            components,
            min_clearance=2.0
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Components",
            report_result["component_count"]
        )

        col2.metric(
            "Errors",
            report_result["total_errors"]
        )

        col3.metric(
            "Warnings",
            report_result["total_warnings"]
        )

        # Generate PDF
        pdf_data = generate_pdf_report(
            components,
            report_result
        )

        st.success("Your inspection report is ready!")

        st.download_button(
            label="Download Inspection Report",
            data=pdf_data,
            file_name="SmartCAD_Inspection_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    else:

        st.info(
            "Add components or load the demo assembly "
            "to generate an inspection report."
        )


    # UNIFIED ENGINEERING INTELLIGENCE REPORT

    st.subheader("Unified Engineering Intelligence Report")

    st.write(
        "Combine CAD geometry, validation, manufacturing, "
        "engineering assessment and revision analysis into one PDF."
    )

    if st.session_state.get("cad_data"):

        if st.button("Generate Unified Engineering Report"):

            pdf_data = generate_unified_report(
                cad_data=st.session_state.cad_data,
                cad_analysis=st.session_state.get("cad_analysis"),
                engineering_assessment=st.session_state.get(
                    "engineering_assessment"
                ),
                manufacturing_result=st.session_state.get(
                    "manufacturing_result"
                ),
                process_plan=st.session_state.get("process_plan"),
                revision_result=st.session_state.get("revision_result")
            )

            st.session_state.unified_pdf = pdf_data

        if st.session_state.get("unified_pdf"):

            st.download_button(
                label="Download Unified Engineering Report",
                data=st.session_state.unified_pdf,
                file_name="SmartCAD_Engineering_Report.pdf",
                mime="application/pdf"
            )

    else:
        st.info("Import a STEP file before generating the report.")

# =========================================
# TAB 6: CAD FILE IMPORT
# =========================================

with tab6:

    st.header("Import CAD Assembly")

    st.write(
        "Upload a complete STEP assembly to extract "
        "individual solid bodies and analyze their geometry."
    )

    uploaded_file = st.file_uploader(
        "Upload STEP Assembly",
        type=["step", "stp"],
        help="Supported formats: .STEP and .STP"
    )

    min_cad_clearance = st.number_input(
        "Minimum clearance (mm)",
        min_value=0.0,
        value=2.0,
        step=0.5,
        key="cad_clearance"
    )

    if st.button(
        "Import and Analyze Assembly",
        type="primary"
    ):

        if uploaded_file is None:

            st.error("Please upload a STEP file first.")

        else:

            temp_path = None

            try:

                suffix = os.path.splitext(
                    uploaded_file.name
                )[1].lower()

                with tempfile.NamedTemporaryFile(
                    suffix=suffix,
                    delete=False
                ) as temp_file:

                    temp_file.write(uploaded_file.getvalue())
                    temp_path = temp_file.name

                with st.spinner(
                    "Importing and analyzing CAD geometry..."
                ):

                    # Step 1: Parse STEP file
                    cad_data = parse_step_file(temp_path)

                    # Step 2: Analyze actual CAD geometry
                    cad_result = analyze_assembly(
                        cad_data,
                        min_clearance=min_cad_clearance
                    )

                    # Step 3: Store results
                    st.session_state.cad_data = cad_data
                    st.session_state.cad_analysis = cad_result
                    st.session_state.cad_file_name = uploaded_file.name

                st.success("CAD assembly imported successfully!")

            except Exception as error:

                st.session_state.cad_data = None
                st.session_state.cad_analysis = None
                st.session_state.cad_file_name = None

                st.error(f"CAD import failed: {error}")

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    # Display imported assembly
    if (
        st.session_state.cad_data is not None
        and st.session_state.cad_analysis is not None
    ):

        cad_data = st.session_state.cad_data
        result = st.session_state.cad_analysis

        st.divider()

        st.subheader("Assembly Overview")

        st.write(
            "Uploaded file:",
            st.session_state.cad_file_name
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Parts", result["total_parts"])
        col2.metric("Collisions", result["collision_count"])
        col3.metric(
            "Clearance Warnings",
            result["clearance_warning_count"]
        )

        st.divider()

        st.subheader("Assembly Dimensions")

        dimensions = cad_data["assembly_dimensions"]

        d1, d2, d3 = st.columns(3)

        d1.metric("Length", f"{dimensions['length']:.2f} mm")
        d2.metric("Width", f"{dimensions['width']:.2f} mm")
        d3.metric("Height", f"{dimensions['height']:.2f} mm")

        st.write(
            "Total Solid Volume:",
            f"{cad_data['total_volume']:.2f} mm³"
        )

        st.write(
            "Total Solid Surface Area:",
            f"{cad_data['total_surface_area']:.2f} mm²"
        )

        st.divider()

        st.subheader("Individual CAD Components")

        part_table = []

        for part in cad_data["parts"]:

            part_table.append({
                "ID": part["id"],
                "Name": part["name"],
                "Length": round(part["length"], 2),
                "Width": round(part["width"], 2),
                "Height": round(part["height"], 2),
                "Volume": round(part["volume"], 2),
                "Surface Area": round(part["surface_area"], 2),
                "Valid": part["is_valid"]
            })

        st.dataframe(
            part_table,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("CAD Geometry Inspection")

        if result["is_valid"]:
            st.success(
                "No solid collisions or invalid solids detected."
            )
        else:
            st.error(
                "Assembly inspection detected errors."
            )

        if result["collisions"]:

            st.subheader("Detected Collisions")

            for collision in result["collisions"]:

                st.error(
                    f"{collision['part_a']} and "
                    f"{collision['part_b']} overlap. "
                    f"Intersection volume: "
                    f"{collision['intersection_volume']:.2f} mm³"
                )

        if result["clearance_warnings"]:

            st.subheader("Clearance Warnings")

            for warning in result["clearance_warnings"]:

                st.warning(
                    f"{warning['part_a']} and "
                    f"{warning['part_b']} have a minimum "
                    f"distance of {warning['distance']:.2f} mm."
                )

        if result["invalid_parts"]:

            st.subheader("Invalid CAD Solids")

            for part in result["invalid_parts"]:

                st.error(
                    f"{part['part']}: {part['reason']}"
                )


    # =====================================
    # DESIGN REVISION COMPARISON
    # =====================================

    st.divider()

    st.header("Design Revision Comparison")

    st.write(
        "Upload two STEP revisions to identify "
        "geometric and dimensional changes."
    )

    revision_a_file = st.file_uploader(
        "Upload Original Revision (STEP)",
        type=["step", "stp"],
        key="revision_a_upload"
    )

    revision_b_file = st.file_uploader(
        "Upload Updated Revision (STEP)",
        type=["step", "stp"],
        key="revision_b_upload"
    )

    if st.button("Compare Design Revisions", type="primary"):

        if revision_a_file is None or revision_b_file is None:

            st.warning("Please upload both STEP files.")

        else:

            temp_paths = []

            try:

                parsed_revisions = []

                for uploaded_file in [
                    revision_a_file,
                    revision_b_file
                ]:

                    suffix = os.path.splitext(
                        uploaded_file.name
                    )[1]

                    with tempfile.NamedTemporaryFile(
                        suffix=suffix,
                        delete=False
                    ) as temp_file:

                        temp_file.write(uploaded_file.getvalue())
                        temp_paths.append(temp_file.name)

                    parsed_revisions.append(
                        parse_step_file(temp_file.name)
                    )

                revision_result = compare_revisions(
                    parsed_revisions[0],
                    parsed_revisions[1]
                )

                st.session_state.revision_result = revision_result

                st.success("Revision comparison completed!")

            except Exception as error:

                st.error(f"Revision comparison failed: {error}")

            finally:

                for path in temp_paths:
                    if os.path.exists(path):
                        os.remove(path)

    revision_result = st.session_state.get("revision_result")

    if revision_result is not None:

        st.divider()

        st.subheader("Revision Comparison Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Original Components",
            revision_result["component_count"]["revision_a"]
        )

        c2.metric(
            "Updated Components",
            revision_result["component_count"]["revision_b"]
        )

        c3.metric(
            "Total Changes",
            revision_result["total_changes"]
        )

        st.subheader("Dimension Comparison")

        st.dataframe(
            [
                {
                    "Dimension": name.title(),
                    "Revision A (mm)": values["revision_a"],
                    "Revision B (mm)": values["revision_b"],
                    "Difference (mm)": values["difference"],
                    "Changed": values["changed"]
                }
                for name, values
                in revision_result["dimension_changes"].items()
            ],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Volume Comparison")

        st.json(revision_result["volume_comparison"])

        st.subheader("Surface Area Comparison")

        st.json(revision_result["surface_area_comparison"])

        st.subheader("Cylindrical Feature Comparison")

        feature_result = revision_result["feature_comparison"]

        f1, f2, f3 = st.columns(3)

        f1.metric("Matched", feature_result["matched"])
        f2.metric("Added", len(feature_result["added"]))
        f3.metric("Removed", len(feature_result["removed"]))

        st.subheader("Detected Design Changes")

        if revision_result["changes"]:

            for change in revision_result["changes"]:

                st.warning(change["message"])

        else:

            st.success(
                "No changes detected by the current comparison metrics."
            )


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "SMART CAD | Integrated Engineering Intelligence Platform • Automated findings are decision support, not engineering certification."
)
