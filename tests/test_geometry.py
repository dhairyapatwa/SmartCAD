
from components.component import Component

from geometry.calculations import (
    get_bounds,
    get_center,
    distance_between_centers,
    distance_between_components
)


def test_get_bounds():
    block = Component(1, "Block A", 10, 5, 4, 0, 0, 0)

    bounds = get_bounds(block)

    assert bounds["min_x"] == 0
    assert bounds["max_x"] == 10
    assert bounds["max_y"] == 5
    assert bounds["max_z"] == 4


def test_get_center():
    block = Component(1, "Block A", 10, 5, 4, 0, 0, 0)

    assert get_center(block) == (5, 2.5, 2)


def test_distance_between_centers():
    block_a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    block_b = Component(2, "B", 5, 5, 4, 20, 0, 0)

    assert distance_between_centers(block_a, block_b) == 17.5


def test_distance_between_components():
    block_a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    block_b = Component(2, "B", 5, 5, 4, 20, 0, 0)

    assert distance_between_components(block_a, block_b) == 10


def test_touching_components():
    block_a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    block_b = Component(2, "B", 5, 5, 4, 10, 0, 0)

    assert distance_between_components(block_a, block_b) == 0
