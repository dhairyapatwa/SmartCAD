
class Component:

    def __init__(self, component_id, name, length, width, height,
                 x=0, y=0, z=0):

        # Component identification
        self.component_id = component_id
        self.name = name

        # Component dimensions
        self.length = length
        self.width = width
        self.height = height

        # Component position
        self.x = x
        self.y = y
        self.z = z

        # Validate dimensions
        self.validate_dimensions()

    def validate_dimensions(self):
        if self.length <= 0 or self.width <= 0 or self.height <= 0:
            raise ValueError("Component dimensions must be positive.")

    def get_volume(self):
        return self.length * self.width * self.height

    def get_surface_area(self):
        return 2 * (
            self.length * self.width
            + self.width * self.height
            + self.height * self.length
        )

    def get_position(self):
        return (self.x, self.y, self.z)

    def get_dimensions(self):
        return (self.length, self.width, self.height)

    def to_dict(self):
        return {
            "id": self.component_id,
            "name": self.name,
            "length": self.length,
            "width": self.width,
            "height": self.height,
            "x": self.x,
            "y": self.y,
            "z": self.z
        }

    def __str__(self):
        return (
            f"{self.name} | "
            f"Dimensions: {self.length} x {self.width} x {self.height} | "
            f"Position: {self.get_position()}"
        )
