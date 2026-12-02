"""Native 3D view: a textured Earth, orbital path and moving satellite."""

import pyvista as pv
from pyvista import examples
from pyvistaqt import QtInteractor
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from orbit import EARTH_RADIUS_KM, OrbitData


class OrbitScene(QWidget):
    """Keep the static geometry on the GPU; only move the satellite actor."""

    def __init__(self, orbit: OrbitData, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.plotter = QtInteractor(self, multi_samples=4, auto_update=False)
        layout.addWidget(self.plotter.interactor)
        self.plotter.set_background("#07101d")

        # PyVista 0.49+ provides load_planet; older releases use load_earth.
        if hasattr(examples.planets, "load_planet"):
            earth = examples.planets.load_planet(
                radius=EARTH_RADIUS_KM, lat_resolution=72, lon_resolution=144
            )
        else:
            earth = examples.planets.load_earth(
                radius=EARTH_RADIUS_KM, lat_resolution=72, lon_resolution=144
            )

        self.plotter.add_mesh(
            earth,
            texture=examples.load_globe_texture(),
            smooth_shading=True,
            show_scalar_bar=False,
        )

        trajectory = pv.lines_from_points(orbit.positions_km)
        self.plotter.add_mesh(
            trajectory,
            color="#61e5e9",
            line_width=3,
            render_lines_as_tubes=True,
            lighting=False,
        )

        # The marker is deliberately exaggerated: a real satellite is tiny
        # compared with Earth and would not be visible on this scale.
        marker = pv.Sphere(radius=150.0, theta_resolution=20, phi_resolution=20)
        self.satellite = self.plotter.add_mesh(
            marker, color="#ffd16b", smooth_shading=True,
        )
        self.satellite.SetPosition(*map(float, orbit.positions_km[0]))

        self.plotter.add_axes(interactive=False)
        self.plotter.camera_position = [
            (35_000, 28_000, 21_000),
            (0, 0, 0),
            (0, 0, 1),
        ]
        self.plotter.reset_camera_clipping_range()

    def move_satellite(self, position_km) -> None:
        """Move one VTK actor; do not rebuild the Earth or orbit."""
        self.satellite.SetPosition(*map(float, position_km))
        self.plotter.render()

    def shutdown(self) -> None:
        self.plotter.close()
