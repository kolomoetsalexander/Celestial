import pyqtgraph as pg
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from orbit import OrbitData


class OrbitCharts(QWidget):
    """Draw static curves once; only move the vertical time cursors."""

    def __init__(self, orbit: OrbitData, parent=None):
        super().__init__(parent)
        pg.setConfigOptions(antialias=True, background="#0d1728", foreground="#cbd7e6")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        time_min = orbit.times_s / 60.0
        self.radius_plot, self.radius_cursor = self._make_plot(
            "Distance to Earth center", "Radius", "km", time_min,
            orbit.radius_km, "#61e5e9",
        )
        self.speed_plot, self.speed_cursor = self._make_plot(
            "Orbital speed", "Speed", "km/s", time_min,
            orbit.speed_km_s, "#ff9975",
        )

        layout.addWidget(self.radius_plot, 1)
        layout.addWidget(self.speed_plot, 1)

    @staticmethod
    def _make_plot(title, ylabel, units, x, y, color):
        widget = pg.PlotWidget(title=title)
        widget.setLabel("bottom", "Time", units="min")
        widget.setLabel("left", ylabel, units=units)
        widget.showGrid(x=True, y=True, alpha=0.15)
        widget.plot(x, y, pen=pg.mkPen(color, width=2))
        widget.setXRange(0, float(x[-1]), padding=0)

        cursor = pg.InfiniteLine(
            pos=0,
            angle=90,
            movable=False,
            pen=pg.mkPen("#ffd16b", width=1.5, style=Qt.PenStyle.DashLine),
        )
        widget.addItem(cursor)
        return widget, cursor

    def set_time(self, elapsed_s: float) -> None:
        time_min = elapsed_s / 60.0
        self.radius_cursor.setPos(time_min)
        self.speed_cursor.setPos(time_min)
