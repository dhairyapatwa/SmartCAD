
from components.component import Component
from validation.validator import validate_assembly
from reports.pdf_report import generate_pdf_report


def test_pdf_generation():
    a = Component(1, "Base", 20, 10, 2)
    b = Component(2, "Block A", 5, 5, 5, 25, 0, 0)

    components = [a, b]
    result = validate_assembly(components)

    pdf = generate_pdf_report(components, result)

    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")


def test_pdf_with_collision():
    a = Component(1, "Block A", 10, 5, 4)
    b = Component(2, "Block B", 5, 5, 4, 8, 0, 0)

    components = [a, b]
    result = validate_assembly(components)

    pdf = generate_pdf_report(components, result)

    assert pdf.startswith(b"%PDF")
    assert result["total_errors"] > 0


def test_pdf_empty_assembly():
    components = []
    result = validate_assembly(components)

    pdf = generate_pdf_report(components, result)

    assert pdf.startswith(b"%PDF")
