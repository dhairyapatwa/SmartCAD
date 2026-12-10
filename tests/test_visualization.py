
from components.component import Component
from visualization.viewer import create_3d_figure


def test_3d_figure_creation():
    a = Component(1, "Block A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "Block B", 5, 5, 4, 20, 0, 0)

    fig = create_3d_figure([a, b])

    assert fig is not None
    assert len(fig.data) == 4


def test_collision_highlighting():
    a = Component(1, "Block A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "Block B", 5, 5, 4, 8, 0, 0)

    fig = create_3d_figure([a, b])

    assert fig.data[0].color == "red"
    assert fig.data[2].color == "red"


def test_non_collision_highlighting():
    a = Component(1, "Block A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "Block B", 5, 5, 4, 20, 0, 0)

    fig = create_3d_figure([a, b])

    assert fig.data[0].color == "green"
    assert fig.data[2].color == "green"


def test_invalid_component_not_displayed():
    a = Component(1, "Block A", 10, 5, 4)
    a.length = -5

    fig = create_3d_figure([a])

    assert len(fig.data) == 0


def test_empty_assembly():
    fig = create_3d_figure([])

    assert len(fig.data) == 0
