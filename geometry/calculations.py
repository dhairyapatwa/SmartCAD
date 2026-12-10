
import math


def get_bounds(component):
    """
    Calculate the minimum and maximum coordinates
    of a rectangular component.
    """

    return {
        "min_x": component.x,
        "max_x": component.x + component.length,

        "min_y": component.y,
        "max_y": component.y + component.width,

        "min_z": component.z,
        "max_z": component.z + component.height
    }


def get_center(component):
    """
    Calculate the centre point of a component.
    """

    return (
        component.x + component.length / 2,
        component.y + component.width / 2,
        component.z + component.height / 2
    )


def distance_between_centers(component1, component2):
    """
    Calculate the Euclidean distance between
    the centres of two components.
    """

    center1 = get_center(component1)
    center2 = get_center(component2)

    return math.dist(center1, center2)


def distance_between_components(component1, component2):
    """
    Calculate the minimum surface-to-surface distance
    between two axis-aligned rectangular components.

    Returns 0 if they overlap or touch.
    """

    bounds1 = get_bounds(component1)
    bounds2 = get_bounds(component2)

    dx = max(
        bounds1["min_x"] - bounds2["max_x"],
        bounds2["min_x"] - bounds1["max_x"],
        0
    )

    dy = max(
        bounds1["min_y"] - bounds2["max_y"],
        bounds2["min_y"] - bounds1["max_y"],
        0
    )

    dz = max(
        bounds1["min_z"] - bounds2["max_z"],
        bounds2["min_z"] - bounds1["max_z"],
        0
    )

    return math.sqrt(dx**2 + dy**2 + dz**2)
