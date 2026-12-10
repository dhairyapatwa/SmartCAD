
import pytest
from components.component import Component


def test_component_creation():
    block = Component(1, "Block A", 10, 5, 4)

    assert block.name == "Block A"
    assert block.get_dimensions() == (10, 5, 4)


def test_volume():
    block = Component(1, "Block A", 10, 5, 4)

    assert block.get_volume() == 200


def test_surface_area():
    block = Component(1, "Block A", 10, 5, 4)

    assert block.get_surface_area() == 220


def test_invalid_dimensions():
    with pytest.raises(ValueError):
        Component(2, "Invalid Block", -5, 4, 3)
