
from pathlib import Path
from build123d import import_step


def parse_step_file(file_path):
    """
    Import a STEP file and extract its individual solid bodies.

    Returns:
        Dictionary containing assembly information,
        individual part properties and actual geometry.
    """

    file_path = Path(file_path)

    # Check whether the file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"STEP file not found: {file_path}"
        )

    # Validate file extension
    if file_path.suffix.lower() not in [".step", ".stp"]:
        raise ValueError(
            "Only .STEP and .STP files are supported."
        )

    if file_path.stat().st_size == 0:
        raise ValueError("The STEP file is empty.")

    # Import actual CAD geometry
    try:
        assembly_shape = import_step(str(file_path))

    except Exception as error:
        raise ValueError(
            f"Unable to import STEP file: {error}"
        ) from error

    # Extract all solid bodies
    solids = assembly_shape.solids()

    if not solids:
        raise ValueError(
            "No solid bodies were found in the STEP file."
        )

    parts = []

    # Extract properties of every solid
    for index, solid in enumerate(solids, start=1):

        bounding_box = solid.bounding_box()

        minimum = bounding_box.min
        maximum = bounding_box.max
        size = bounding_box.size

        part_name = (
            solid.label.strip()
            if solid.label and solid.label.strip()
            else f"Part {index}"
        )

        part_data = {
            "id": index,
            "name": part_name,

            "length": float(size.X),
            "width": float(size.Y),
            "height": float(size.Z),

            "x": float(minimum.X),
            "y": float(minimum.Y),
            "z": float(minimum.Z),

            "volume": float(solid.volume),
            "surface_area": float(solid.area),

            "is_valid": bool(solid.is_valid),

            # Preserve the actual CAD geometry
            "shape": solid
        }

        parts.append(part_data)

    # Calculate overall assembly information
    assembly_bounds = assembly_shape.bounding_box()

    assembly_size = assembly_bounds.size

    total_volume = sum(
        part["volume"] for part in parts
    )

    total_surface_area = sum(
        part["surface_area"] for part in parts
    )

    return {
        "file_name": file_path.name,

        "total_parts": len(parts),

        "assembly_dimensions": {
            "length": float(assembly_size.X),
            "width": float(assembly_size.Y),
            "height": float(assembly_size.Z)
        },

        "total_volume": total_volume,
        "total_surface_area": total_surface_area,

        "parts": parts,

        # Preserve complete imported geometry
        "assembly_shape": assembly_shape
    }
