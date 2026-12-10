
import plotly.io as pio

from components.component import Component
from visualization.viewer import create_3d_figure


components = [
    Component(1, "Base", 20, 10, 2, 0, 0, 0),
    Component(2, "Block A", 5, 5, 5, 2, 2, 2),
    Component(3, "Block B", 5, 5, 5, 5, 2, 2),
    Component(4, "Block C", 5, 5, 5, 25, 0, 0)
]

fig = create_3d_figure(components)

pio.write_html(fig, "smartcad_preview.html", auto_open=True)

print("3D preview generated successfully!")
