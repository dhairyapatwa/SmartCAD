
from cad_import.assembly_structure import build_assembly_tree


def test_assembly_tree_contains_all_parts():

    data = {
        "file_name": "test.step",
        "parts": [
            {
                "id": 1,
                "name": "Flange",
                "length": 100,
                "width": 100,
                "height": 10,
                "x": 0,
                "y": 0,
                "z": 0,
                "volume": 1000,
                "surface_area": 500,
                "is_valid": True
            }
        ]
    }

    tree = build_assembly_tree(data)

    assert tree["total_parts"] == 1
    assert tree["children"][0]["name"] == "Flange"


def test_assembly_tree_preserves_component_position():

    data = {
        "file_name": "test.step",
        "parts": [
            {
                "id": 1,
                "name": "Shaft",
                "length": 50,
                "width": 10,
                "height": 10,
                "x": 20,
                "y": 30,
                "z": 40,
                "volume": 100,
                "surface_area": 200,
                "is_valid": True
            }
        ]
    }

    tree = build_assembly_tree(data)

    position = tree["children"][0]["position"]

    assert position["x"] == 20
    assert position["y"] == 30
    assert position["z"] == 40


def test_empty_assembly():

    tree = build_assembly_tree({
        "file_name": "empty.step",
        "parts": []
    })

    assert tree["total_parts"] == 0
    assert tree["children"] == []
