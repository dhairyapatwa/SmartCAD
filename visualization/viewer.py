
import plotly.graph_objects as go

from geometry.collision import check_collision


def create_3d_figure(components):
    """
    Create an interactive 3D visualization of an assembly.

    Green = No detected collision
    Red = Component involved in a collision
    """

    fig = go.Figure()

    # Identify components involved in collisions
    colliding_ids = set()

    for i in range(len(components)):
        for j in range(i + 1, len(components)):

            a = components[i]
            b = components[j]

            if check_collision(a, b):
                colliding_ids.add(a.component_id)
                colliding_ids.add(b.component_id)

    # Draw every valid component
    for component in components:

        if (
            component.length <= 0
            or component.width <= 0
            or component.height <= 0
        ):
            continue

        x0 = component.x
        y0 = component.y
        z0 = component.z

        x1 = x0 + component.length
        y1 = y0 + component.width
        z1 = z0 + component.height

        # Eight corners of the rectangular component
        x = [x0, x1, x1, x0, x0, x1, x1, x0]
        y = [y0, y0, y1, y1, y0, y0, y1, y1]
        z = [z0, z0, z0, z0, z1, z1, z1, z1]

        # Triangular faces of the cuboid
        i = [0, 0, 4, 4, 0, 0, 1, 1, 2, 2, 3, 3]
        j = [2, 3, 5, 6, 1, 5, 2, 6, 3, 7, 0, 4]
        k = [1, 2, 6, 7, 5, 4, 6, 5, 7, 6, 4, 7]

        # Choose color based on collision status
        if component.component_id in colliding_ids:
            color = "red"
        else:
            color = "green"

        fig.add_trace(
            go.Mesh3d(
                x=x,
                y=y,
                z=z,
                i=i,
                j=j,
                k=k,
                color=color,
                opacity=0.65,
                name=component.name,
                hovertext=(
                    f"Name: {component.name}<br>"
                    f"Dimensions: {component.length} x "
                    f"{component.width} x {component.height}<br>"
                    f"Position: {component.x}, "
                    f"{component.y}, {component.z}"
                ),
                hoverinfo="text",
                showlegend=True
            )
        )

        # Draw component edges
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7)
        ]

        edge_x = []
        edge_y = []
        edge_z = []

        for start, end in edges:
            edge_x.extend([x[start], x[end], None])
            edge_y.extend([y[start], y[end], None])
            edge_z.extend([z[start], z[end], None])

        fig.add_trace(
            go.Scatter3d(
                x=edge_x,
                y=edge_y,
                z=edge_z,
                mode="lines",
                line=dict(color="black", width=3),
                showlegend=False,
                hoverinfo="skip"
            )
        )

    fig.update_layout(
        title="SMART CAD - 3D Assembly Viewer",

        scene=dict(
            xaxis_title="X (mm)",
            yaxis_title="Y (mm)",
            zaxis_title="Z (mm)",
            aspectmode="data"
        ),

        margin=dict(l=0, r=0, b=0, t=50),
        legend_title="Components"
    )

    return fig
