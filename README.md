# SmartCAD
An Integrated Engineering Intelligence Platform for CAD assembly analysis, engineering validation, manufacturing intelligence and revision comparison.
<div align="center">

# SMART CAD
### Integrated Engineering Intelligence Platform

**From 3D CAD geometry inspection to explainable engineering decisions.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![3D](https://img.shields.io/badge/3D%20Geometry-build123d-0A7EA4)](https://build123d.readthedocs.io/)
[![Visualization](https://img.shields.io/badge/Visualization-Plotly-3F4F75?logo=plotly)](https://plotly.com/python/)
[![Reports](https://img.shields.io/badge/Reports-ReportLab-2E7D32)](https://www.reportlab.com/)

[Overview](#-overview) · [Features](#-key-features) · [Architecture](#-system-architecture) · [Setup](#-getting-started) · [Usage](#-using-smart-cad) · [Limitations](#-engineering-scope--limitations)

</div>

---

## 📌 Overview

**Smart CAD** is a Python-based engineering intelligence application that brings together CAD model inspection, assembly validation, preliminary manufacturability screening, revision comparison and engineering reporting in one Streamlit workspace.

The application imports STEP models, extracts solid geometry and geometric properties, visualizes the imported parts in 3D, and runs a set of geometry-based checks. It then organizes detected conditions into engineering findings with evidence and suggested actions.

Smart CAD is designed as a **decision-support and early-screening tool** for engineering workflows. It does not replace detailed CAD/CAE validation, a qualified manufacturing review, or formal product certification.

### The problem it addresses

Engineering teams often need to move between separate tools and manual checks to:

- Understand the geometry contained in a CAD assembly.
- Identify invalid solids, geometric interference and small clearances.
- Review cylindrical features such as possible holes and bores.
- Perform an initial manufacturability screening.
- Understand what changed between two design revisions.
- Communicate findings in a structured engineering report.

Smart CAD combines these activities into a single workflow and connects geometric observations to readable engineering findings.

---

## ✨ Key Features

### 1. STEP CAD Import and Geometry Extraction

- Imports `.step` and `.stp` files using `build123d`.
- Extracts solid bodies from the imported shape.
- Collects per-solid properties:
  - Part name and identifier
  - Length, width and height from the solid bounding box
  - Position coordinates
  - Volume and surface area
  - Geometry validity
- Calculates overall assembly dimensions, total volume and total surface area.
- Preserves imported shape objects for downstream geometry analysis and visualization.

### 2. Interactive 3D Visualization

- Displays imported solid geometry using Plotly 3D mesh rendering.
- Supports inspection of the extracted parts in the application.
- Provides geometry-related hover information through the STEP viewer.
- Includes a separate component-based 3D workspace for manually defined demo assemblies.

### 3. Assembly Geometry Analysis

The assembly analyzer evaluates extracted solid geometry and reports:

| Check | What it evaluates |
|---|---|
| Geometry integrity | Whether an extracted solid is valid or missing |
| Solid interference | Whether two solids have a positive intersection volume above the configured tolerance |
| Minimum clearance | Whether the measured distance between non-interfering solids is below the configured clearance threshold |

The analyzer first uses bounding boxes as a preliminary filter, then performs solid intersection and distance calculations where required.

### 4. Engineering Risk Classification

The validation classifier converts geometry-analysis output into structured findings.

| Finding | Interpretation |
|---|---|
| Interference | Overlapping solid geometry; classified as critical |
| Insufficient clearance | Measured separation below the configured screening threshold |
| Surface contact | Near-zero distance without detected positive intersection volume |
| Geometry integrity | Invalid or missing CAD geometry |

Each finding can include affected components, supporting geometric evidence, an explanation and a suggested action. Findings are grouped by severity to make review easier.

### 5. Cylindrical Feature Detection and Classification

Smart CAD inspects cylindrical faces in valid solids and extracts geometric descriptors such as:

- Radius and diameter
- Estimated axial length
- Axis direction and position
- Surface area
- Source part and face index

The feature classifier uses geometric and bounding-box heuristics to categorize cylindrical surfaces into:

- External cylindrical surfaces
- Through-hole candidates
- Internal cylindrical candidates
- Unclassified cylindrical features

These are **feature candidates**, not guaranteed semantic or manufacturing-feature recognition.

### 6. Preliminary Manufacturing Intelligence

The manufacturing analyzer performs rule-based screening using configurable thresholds. Its checks include:

- Overall part dimensions
- Small overall dimensions
- Extreme aspect ratios
- Estimated hole-to-edge margin
- Estimated material spacing between aligned hole candidates
- Minimum cylindrical feature size
- Machining orientation inferred from the dominant cylinder axis

Findings include a severity, evidence and a recommendation for engineering review.

### 7. Machining Process Recommendations

The process planner uses classified cylindrical feature candidates to generate preliminary operation suggestions.

Examples include:

- Precision drilling
- Drilling, with reaming if tighter tolerance is required
- Boring or drilling followed by finishing
- Deep-hole drilling review

Recommendations are based on feature diameter, estimated depth, depth-to-diameter ratio and dominant axis orientation. They are intended to guide review, not generate production-ready CNC toolpaths.

### 8. Revision Comparison

The revision comparator accepts two parsed STEP models and compares:

- Extracted solid count
- Overall length, width and height
- Total volume
- Total surface area
- Cylindrical feature candidates

It reports dimensional changes, volume and surface-area differences, and candidate cylindrical features that appear added or removed according to geometric descriptors.

### 9. Engineering Advisor

The engineering advisor consolidates findings from validation and manufacturability analysis into a prioritized assessment.

It provides:

- Overall engineering status
- A heuristic quality score
- Severity-weighted findings
- Explanations and recommendations
- A revision summary when comparison data is supplied

The score is a project-defined heuristic for prioritization. It is **not** a certified quality, safety or compliance rating.

### 10. Unified PDF Engineering Report

Smart CAD can generate a consolidated PDF report containing the available results, including:

- CAD assembly overview
- Extracted part properties
- Geometry and assembly validation
- Engineering risk assessment
- Manufacturability findings
- Machining process recommendations
- Revision comparison information

The report is generated with ReportLab and can be downloaded from the Streamlit interface.

### 11. System Readiness Check

A system-health module checks whether key Smart CAD modules can be imported and reports their readiness status. This is a module availability check; it is not a full performance, deployment or end-to-end integration test.

---

## 🧭 Application Workflow

The recommended workflow is:

```text
        ┌──────────────────────┐
        │   Launch Smart CAD   │
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │  Upload STEP Model   │
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │ Extract Solid Bodies │
        │ & Geometry Properties│
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │  Inspect 3D Model    │
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │ Assembly Validation  │
        │ Collision & Clearance│
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │ Feature & Manufacturing│
        │       Screening       │
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │ Engineering Advisor │
        │ & Process Suggestions│
        └──────────┬───────────┘
                   │
          ┌────────┴────────┐
          ▼                 ▼
┌─────────────────┐  ┌─────────────────┐
│ Compare Revisions│  │ Export PDF      │
└─────────────────┘  └─────────────────┘
```

---

## 🏗️ System Architecture

Smart CAD follows a modular architecture. The Streamlit application coordinates the user workflow, while dedicated Python packages handle CAD import, geometry operations, engineering interpretation, revision comparison and reporting.

```text
                         ┌────────────────────────┐
                         │     Streamlit UI       │
                         │         app.py         │
                         └───────────┬────────────┘
                                     │
             ┌───────────────────────┼──────────────────────┐
             │                       │                      │
             ▼                       ▼                      ▼
   ┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
   │   CAD Import     │   │  Visualization   │   │ Component &      │
   │   STEP Parser    │   │  STEP Viewer     │   │ Manual Assembly  │
   └────────┬─────────┘   └──────────────────┘   └──────────────────┘
            │
            ▼
   ┌──────────────────┐
   │ Geometry Analysis│
   │ Collision/Clearance│
   └────────┬─────────┘
            │
            ▼
   ┌──────────────────────────────────────────┐
   │          Engineering Intelligence        │
   │                                          │
   │  Validation Classification               │
   │  Cylindrical Feature Detection            │
   │  Feature Classification                   │
   │  Manufacturing Screening                  │
   │  Engineering Advisor                      │
   │  Machining Process Planner                │
   └────────────────────┬─────────────────────┘
                        │
             ┌──────────┴──────────┐
             ▼                     ▼
   ┌──────────────────┐  ┌──────────────────┐
   │ Revision         │  │ Unified PDF      │
   │ Comparator       │  │ Reporting        │
   └──────────────────┘  └──────────────────┘
```

### Repository Structure

```text
SmartCAD/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── cad_import/
│   ├── step_parser.py
│   ├── assembly_analyzer.py
│   └── assembly_structure.py
│
├── components/
│   └── component.py
│
├── geometry/
│   ├── calculations.py
│   └── collision.py
│
├── intelligence/
│   ├── validation_classifier.py
│   ├── hole_detector.py
│   ├── feature_classifier.py
│   ├── manufacturing_analyzer.py
│   ├── engineering_advisor.py
│   ├── process_planner.py
│   └── system_health.py
│
├── revision/
│   └── revision_comparator.py
│
├── validation/
│   └── validator.py
│
├── visualization/
│   ├── viewer.py
│   └── step_viewer.py
│
├── reports/
│   ├── pdf_report.py
│   └── unified_report.py
│
├── data/
│   └── sample_data.json
│
├── tests/
│   └── test_*.py
│
├── preview_3d.py
└── smartcad_preview.html
```

---

## 🛠️ Technology Stack

| Technology | Role in Smart CAD |
|---|---|
| Python | Core application and engineering logic |
| Streamlit | Interactive web application |
| build123d | STEP import and solid geometry operations |
| Plotly | 3D geometry visualization and charts |
| NumPy | Numerical operations |
| Pandas | Tabular data handling |
| ReportLab | PDF report generation |
| Pytest | Automated testing |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or newer is recommended.
- Git
- pip
- A supported environment for `build123d` and its CAD dependencies.

> **Dependency note:** The current `requirements.txt` lists Streamlit, NumPy, Pandas, Plotly, Pytest and ReportLab. The STEP import and geometry modules also import `build123d`, so install it separately unless you have added it to your dependency file.

### 1. Clone the repository

```bash
git clone https://github.com/dhairyapatwa/SmartCAD.git
cd SmartCAD
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows PowerShell**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Install project dependencies

```bash
pip install -r requirements.txt
pip install build123d
```

If `build123d` installation fails, check its platform-specific installation requirements and supported Python version in the official documentation.

### 4. Run the application

```bash
streamlit run app.py
```

Streamlit will print a local URL, normally:

```text
http://localhost:8501
```

Open that URL in your browser.

---

## 🖥️ Using Smart CAD

### A. Start the application

Launch the app using `streamlit run app.py`. The main workspace provides the dashboard and the available engineering modules.

### B. Load a demo assembly

Use **Load Demo Assembly** in the sidebar to populate the manual component workspace with sample cuboid components. This is useful for exploring the basic component validation workflow without uploading a STEP file.

### C. Import a STEP model

Navigate to the CAD Import workspace and upload a `.step` or `.stp` file. Smart CAD extracts the solid bodies and their geometric properties.

### D. Inspect the geometry

Use the 3D viewer to inspect the imported geometry. Review the extracted part inventory and geometry properties.

### E. Run engineering checks

Run assembly analysis to review invalid solids, detected solid interference and clearance warnings. Review the classified findings and their supporting measurements.

### F. Review manufacturing intelligence

Inspect detected cylindrical features, feature classifications and preliminary manufacturability findings. Review the process planner's suggested operations and warnings.

### G. Compare revisions

Upload two STEP revisions in the revision comparison workspace. Review the differences in extracted solids, overall dimensions, volume, surface area and cylindrical feature candidates.

### H. Export the engineering report

Use the Reports workspace to generate and download the unified PDF report for the available analysis results.

---

## 🧪 Testing

The project includes automated tests for core geometry, assembly analysis, validation, STEP parsing, visualization and report generation.

Run the test suite from the repository root:

```bash
python -m pytest -q
```

For more detailed test output:

```bash
python -m pytest -v
```

A successful test run indicates that the covered automated checks passed in that environment. It does not by itself certify the application for production engineering use.

---

## ⚙️ Configuration and Screening Thresholds

Several analysis functions expose configurable thresholds.

| Module | Parameter | Default | Purpose |
|---|---|---:|---|
| Assembly analyzer | `min_clearance` | `2.0` mm | Clearance screening threshold |
| Assembly analyzer | `volume_tolerance` | `1e-6` | Intersection-volume tolerance |
| Validation classifier | `min_clearance` | `2.0` mm | Risk interpretation threshold |
| Feature detector | `radius_tolerance` | `1e-4` | Minimum accepted radius tolerance |
| Feature classifier | `tolerance` | `0.2` | Geometric classification tolerance |
| Manufacturing analyzer | `min_feature_size` | `2.0` mm | Small-feature screening threshold |
| Manufacturing analyzer | `max_aspect_ratio` | `20.0` | Aspect-ratio screening threshold |
| Manufacturing analyzer | `min_edge_distance` | `2.0` mm | Estimated hole-edge margin threshold |
| Manufacturing analyzer | `min_web_thickness` | `2.0` mm | Estimated hole-to-hole web threshold |
| Manufacturing analyzer | `min_hole_diameter` | `3.0` mm | Minimum hole-diameter screening threshold |
| Process planner | `max_drilling_depth_ratio` | `8.0` | Deep-hole review threshold |
| Process planner | `min_hole_diameter` | `3.0` mm | Small-hole review threshold |
| Revision comparator | `tolerance` | `0.01` | Metric comparison tolerance |

These values are configurable project defaults for preliminary screening. They are not universal manufacturing standards or design acceptance criteria. Always choose thresholds based on the actual part, material, process, tolerances and engineering requirements.

---

## 🔍 Engineering Scope & Limitations

Smart CAD is an engineering decision-support prototype. Its results should be interpreted with the following limitations in mind.

### CAD import and assembly structure

- STEP import extracts solid bodies from the imported shape.
- The current parser uses `assembly_shape.solids()` and builds a flat solid inventory.
- Native assembly hierarchy, component instances, constraints, mates and persistent CAD identifiers are not guaranteed to be preserved.

### Geometry analysis

- Collision and distance analysis operate on the imported solid geometry.
- Results depend on the quality and validity of the source CAD geometry and the geometric kernel.
- The application does not perform a complete tolerance-stack analysis or kinematic simulation.

### Feature recognition

- Cylindrical faces are detected from geometric surface types.
- Through-hole and internal-feature labels are heuristic candidates based on axis alignment, face length and bounding-box relationships.
- Complex topology, partial cylindrical faces, countersinks, threads and non-axis-aligned features may require additional interpretation.

### Manufacturability

- Hole-edge margins and hole-to-hole spacing are estimates based on detected feature geometry and part bounds.
- The current screening does not fully verify cutter accessibility, tool reach, material properties, machine capability, fixturing, surface finish or GD&T.
- Process suggestions are preliminary rules, not validated manufacturing instructions or CNC toolpaths.

### Revision comparison

- Revision comparison checks selected global metrics and cylindrical feature descriptors.
- Feature matching uses part names and rounded geometric descriptors.
- It is not a persistent-ID-based CAD comparison and does not produce a full surface-deviation or topology-change map.

### Engineering assessment

- Risk classification and quality scoring use project-defined rules and weights.
- Scores and severity labels are intended to prioritize review, not certify product quality, structural integrity, safety or regulatory compliance.

**Always have a qualified design, manufacturing or quality engineer review important findings before making release or production decisions.**

---

## 🛣️ Future Enhancements

Potential next development areas include:

- Preserve and display native STEP assembly hierarchy and component instances.
- Add richer 3D selection, issue highlighting and component-level inspection.
- Improve feature recognition using topology-aware geometric methods.
- Add more robust hole, pocket, slot, chamfer, fillet and thread candidate recognition.
- Improve manufacturability checks with material, tool, machine and setup constraints.
- Add tolerance-aware clearance and fit analysis.
- Add visual revision overlays and localized geometry deviation analysis.
- Add exportable structured analysis data alongside PDF reports.
- Expand automated tests with representative real-world STEP assemblies.
- Add deployment configuration and continuous integration.

These are development opportunities, not claims about currently implemented functionality.

---

## 🤝 Contributing

Contributions, bug reports and feature suggestions are welcome.

1. Fork the repository.
2. Create a feature branch:

   ```bash
   git checkout -b feature/your-feature-name
   ```

3. Make your changes and add or update tests.
4. Run the test suite:

   ```bash
   python -m pytest -q
   ```

5. Commit your changes:

   ```bash
   git commit -m "Add: describe your change"
   ```

6. Push the branch and open a Pull Request.

For significant changes, open an issue first to discuss the proposed implementation.

---

## 📄 License

No license has currently been specified in this repository. Unless a license is added, standard copyright restrictions apply and reuse, modification or redistribution should not be assumed to be permitted.

---

## 👩‍💻 Project

**Smart CAD — Integrated Engineering Intelligence Platform**

Developed by **Dhairya Patwa**

- GitHub: [@dhairyapatwa](https://github.com/dhairyapatwa)
- Repository: [github.com/dhairyapatwa/SmartCAD](https://github.com/dhairyapatwa/SmartCAD)

---

<div align="center">

**SMART CAD**

*Making CAD geometry easier to inspect, engineering risks easier to understand, and design decisions easier to communicate.*

</div>
