
def build_assembly_tree(parsed_data):
    """
    Build a structured inventory of the solids
    extracted from an imported STEP file.

    Note: This is a flat solid inventory for now,
    not the original STEP product hierarchy.
    """

    parts = parsed_data.get("parts", [])

    assembly = {
        "name": parsed_data.get("file_name", "Imported Assembly"),
        "type": "assembly",
        "total_parts": len(parts),
        "children": []
    }

    for part in parts:

        component = {
            "id": part.get("id"),
            "name": part.get("name", "Unnamed Part"),
            "type": "component",

            "dimensions": {
                "length": part.get("length", 0),
                "width": part.get("width", 0),
                "height": part.get("height", 0)
            },

            "position": {
                "x": part.get("x", 0),
                "y": part.get("y", 0),
                "z": part.get("z", 0)
            },

            "volume": part.get("volume", 0),
            "surface_area": part.get("surface_area", 0),
            "is_valid": part.get("is_valid", False)
        }

        assembly["children"].append(component)

    return assembly
