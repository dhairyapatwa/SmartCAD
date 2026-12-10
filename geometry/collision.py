
from geometry.calculations import get_bounds


def check_collision(component1, component2):
    """
    Check whether two axis-aligned components overlap.

    Touching faces are not considered collisions.
    """

    bounds1 = get_bounds(component1)
    bounds2 = get_bounds(component2)

    overlap_x = (
        bounds1["min_x"] < bounds2["max_x"]
        and bounds1["max_x"] > bounds2["min_x"]
    )

    overlap_y = (
        bounds1["min_y"] < bounds2["max_y"]
        and bounds1["max_y"] > bounds2["min_y"]
    )

    overlap_z = (
        bounds1["min_z"] < bounds2["max_z"]
        and bounds1["max_z"] > bounds2["min_z"]
    )

    return overlap_x and overlap_y and overlap_z


def get_intersection_volume(component1, component2):
    """
    Calculate the volume shared by two components.

    Returns zero when components do not overlap.
    """

    if not check_collision(component1, component2):
        return 0

    bounds1 = get_bounds(component1)
    bounds2 = get_bounds(component2)

    overlap_x = (
        min(bounds1["max_x"], bounds2["max_x"])
        - max(bounds1["min_x"], bounds2["min_x"])
    )

    overlap_y = (
        min(bounds1["max_y"], bounds2["max_y"])
        - max(bounds1["min_y"], bounds2["min_y"])
    )

    overlap_z = (
        min(bounds1["max_z"], bounds2["max_z"])
        - max(bounds1["min_z"], bounds2["min_z"])
    )

    return overlap_x * overlap_y * overlap_z
