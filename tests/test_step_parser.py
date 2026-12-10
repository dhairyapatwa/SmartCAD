
import pytest

from build123d import Box, export_step

from cad_import.step_parser import parse_step_file


def create_sample_step(path):
    """Create a real STEP file for testing."""

    sample_part = Box(10, 5, 4)

    export_step(sample_part, str(path))

    return path


def test_step_import(tmp_path):

    step_file = tmp_path / "sample.step"

    create_sample_step(step_file)

    result = parse_step_file(step_file)

    assert result["file_name"] == "sample.step"
    assert result["total_parts"] == 1


def test_step_dimensions(tmp_path):

    step_file = tmp_path / "dimensions.step"

    create_sample_step(step_file)

    result = parse_step_file(step_file)

    part = result["parts"][0]

    assert part["length"] == pytest.approx(10)
    assert part["width"] == pytest.approx(5)
    assert part["height"] == pytest.approx(4)


def test_step_volume(tmp_path):

    step_file = tmp_path / "volume.step"

    create_sample_step(step_file)

    result = parse_step_file(step_file)

    assert result["parts"][0]["volume"] == pytest.approx(200)


def test_missing_step_file():

    with pytest.raises(FileNotFoundError):

        parse_step_file("nonexistent.step")


def test_invalid_file_extension(tmp_path):

    invalid_file = tmp_path / "model.txt"

    invalid_file.write_text("Invalid CAD file")

    with pytest.raises(ValueError):

        parse_step_file(invalid_file)


def test_empty_step_file(tmp_path):

    empty_file = tmp_path / "empty.step"

    empty_file.write_text("")

    with pytest.raises(ValueError):

        parse_step_file(empty_file)
