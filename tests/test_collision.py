
from components.component import Component

from geometry.collision import (
    check_collision,
    get_intersection_volume
)


def test_overlapping_components():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 8, 0, 0)

    assert check_collision(a, b) is True


def test_separate_components():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 20, 0, 0)

    assert check_collision(a, b) is False


def test_touching_components():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 10, 0, 0)

    assert check_collision(a, b) is False


def test_intersection_volume():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 8, 0, 0)

    assert get_intersection_volume(a, b) == 40


def test_no_intersection_volume():
    a = Component(1, "A", 10, 5, 4, 0, 0, 0)
    b = Component(2, "B", 5, 5, 4, 20, 0, 0)

    assert get_intersection_volume(a, b) == 0
