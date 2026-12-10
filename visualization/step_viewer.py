from build123d import vertices
import plotly.graph_objects as go


PART_COLORS = [
    "#38BDF8", "#34D399", "#FBBF24", "#A78BFA",
    "#22D3EE", "#F472B6", "#A3E635", "#FB923C",
]


def create_step_figure(
    parsed_data,
    highlighted_parts=None,
    selected_part=None,
    show_axes=True,
    height=680
):
    """
    Render imported STEP solids as interactive Plotly meshes.

    highlighted_parts: optional iterable of part names to highlight in red.
    selected_part: optional part name to emphasize.
    Existing call signature create_step_figure(parsed_data) remains supported.
    """
    fig = go.Figure()
    parts = parsed_data.get("parts", [])
    highlighted = set(highlighted_parts or [])

    if not parts:
        fig.update_layout(
            template="plotly_dark",
            annotations=[dict(
                text="No STEP solids available to display",
                x=0.5, y=0.5, xref="paper", yref="paper",
                showarrow=False, font=dict(size=16, color="#94A3B8")
            )],
            height=height
        )
        return fig

    for index, part in enumerate(parts):
        shape = part.get("shape")
        if shape is None:
            continue

        mesh_vertices, triangles = shape.tessellate(
            tolerance=0.08,
            angular_tolerance=0.08
        )

        if not mesh_vertices or not triangles:
            continue

        x = [vertex.X for vertex in mesh_vertices]
        y = [vertex.Y for vertex in mesh_vertices]
        z = [vertex.Z for vertex in mesh_vertices]

        i = [triangle[0] for triangle in triangles]
        j = [triangle[1] for triangle in triangles]
        k = [triangle[2] for triangle in triangles]

        name = part.get("name", f"Part {index + 1}")
        is_valid = bool(part.get("is_valid", False))

        if name in highlighted or not is_valid:
            color = "#F87171"
        elif selected_part and name == selected_part:
            color = "#FBBF24"
        else:
            color = PART_COLORS[index % len(PART_COLORS)]

        length = float(part.get("length", 0))
        width = float(part.get("width", 0))
        height_value = float(part.get("height", 0))
        volume = float(part.get("volume", 0))
        surface_area = float(part.get("surface_area", 0))

        hover_text = (
            f"<b>{name}</b><br>"
            f"Length: {length:.2f} mm<br>"
            f"Width: {width:.2f} mm<br>"
            f"Height: {height_value:.2f} mm<br>"
            f"Volume: {volume:.2f} mm³<br>"
            f"Surface area: {surface_area:.2f} mm²<br>"
            f"Geometry valid: {'Yes' if is_valid else 'No'}"
        )

        fig.add_trace(go.Mesh3d(
            x=x, y=y, z=z,
            i=i, j=j, k=k,
            color=color,
            opacity=0.98,
            name=name,
            text=[hover_text] * len(x),
            hovertemplate="%{text}<extra></extra>",
            flatshading=False,
            lighting=dict(
                ambient=0.58,
                diffuse=0.82,
                specular=0.35,
                roughness=0.55,
                fresnel=0.12
            ),
            lightposition=dict(x=100, y=200, z=300),
            showlegend=True
        ))

    fig.update_layout(
        template="plotly_dark",
        title=dict(
            text="3D Assembly Inspection",
            x=0.02,
            font=dict(size=18, color="#E2E8F0")
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#CBD5E1", family="Inter, Arial, sans-serif"),
        scene=dict(
            xaxis_title="X (mm)",
            yaxis_title="Y (mm)",
            zaxis_title="Z (mm)",
            aspectmode="data",
            bgcolor="rgba(0,0,0,0)",
            xaxis=dict(
                showbackground=True,
                backgroundcolor="rgba(30,41,59,.35)",
                gridcolor="rgba(148,163,184,.18)",
                zerolinecolor="rgba(148,163,184,.3)",
                visible=show_axes
            ),
            yaxis=dict(
                showbackground=True,
                backgroundcolor="rgba(30,41,59,.35)",
                gridcolor="rgba(148,163,184,.18)",
                zerolinecolor="rgba(148,163,184,.3)",
                visible=show_axes
            ),
            zaxis=dict(
                showbackground=True,
                backgroundcolor="rgba(30,41,59,.35)",
                gridcolor="rgba(148,163,184,.18)",
                zerolinecolor="rgba(148,163,184,.3)",
                visible=show_axes
            ),
            camera=dict(eye=dict(x=1.65, y=1.65, z=1.2))
        ),
        margin=dict(l=0, r=0, b=0, t=55),
        legend=dict(
            title="CAD components",
            bgcolor="rgba(15,23,42,.55)",
            bordercolor="rgba(148,163,184,.2)",
            borderwidth=1
        ),
        height=height
    )

    return fig
