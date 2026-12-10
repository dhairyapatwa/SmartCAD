
import math
from build123d import GeomType


def detect_cylindrical_features(parsed_data, radius_tolerance=1e-4):

    if radius_tolerance <= 0:
        raise ValueError("Radius tolerance must be positive.")

    detected_features = []

    for part in parsed_data.get("parts", []):

        shape = part.get("shape")

        if shape is None or not shape.is_valid:
            continue

        for face_index, face in enumerate(shape.faces()):

            try:
                if face.geom_type != GeomType.CYLINDER:
                    continue

                radius = float(face.radius)

                if not math.isfinite(radius) or radius <= radius_tolerance:
                    continue

                axis = face.axis_of_rotation

                if axis is None:
                    continue

                direction = axis.direction
                position = axis.position

                axial_length = float(face.area) / (2 * math.pi * radius)

                detected_features.append({
                    "part": part.get("name", "Unnamed Part"),
                    "face_index": face_index,
                    "feature_type": "cylindrical_surface",
                    "radius": round(radius, 4),
                    "diameter": round(2 * radius, 4),
                    "axial_length": round(axial_length, 4),
                    "axis_direction": {
                        "x": round(float(direction.X), 4),
                        "y": round(float(direction.Y), 4),
                        "z": round(float(direction.Z), 4)
                    },
                    "axis_position": {
                        "x": round(float(position.X), 4),
                        "y": round(float(position.Y), 4),
                        "z": round(float(position.Z), 4)
                    },
                    "surface_area": round(float(face.area), 4)
                })

            except (AttributeError, TypeError, ValueError):
                continue

    return {
        "total_features": len(detected_features),
        "features": detected_features
    }
