"""Qt application window and frame-rate-independent animation controller."""

import time

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from charts import OrbitCharts
from orbit import OrbitData, OrbitParameters
from scene import OrbitScene


class MainWindow(QMainWindow):
    def __init__(self, orbit: OrbitData, parameters: OrbitParameters):
        super().__init__()
        self.setWindowTitle("HarmoniaMundi | Orbital Visualizer")
        self.resize(1500, 900)

        self.orbit = orbit
        self.phase = 0.0
        self.playing = False
        self.last_tick = 0.0

        self.scene = OrbitScene(orbit)
        self.charts = OrbitCharts(orbit)

        self.play_button = QPushButton("▶  Play")
        self.play_button.clicked.connect(self.toggle_playback)

        self.seek = QSlider(Qt.Orientation.Horizontal)
        self.seek.setRange(0, 1000)
        self.seek.valueChanged.connect(self.seek_changed)

        self.duration = QComboBox()
        for seconds in (12, 24, 48, 96):
            self.duration.addItem(f"{seconds} s / orbit", seconds)
        self.duration.setCurrentIndex(1)

        self.telemetry = QLabel()
        self.telemetry.setWordWrap(True)

        sidebar = QWidget()
        controls = QVBoxLayout(sidebar)
        controls.setContentsMargins(14, 14, 14, 14)
        controls.setSpacing(12)

        title = QLabel("ORBITAL PARAMETERS")
        title.setObjectName("sectionTitle")
        controls.addWidget(title)
        controls.addWidget(QLabel(self._summary(parameters)))
        controls.addSpacing(10)
        controls.addWidget(self.charts, 1)
        controls.addWidget(self.telemetry)
        controls.addWidget(self.seek)

        playback = QHBoxLayout()
        playback.addWidget(self.play_button)
        playback.addWidget(self.duration)
        controls.addLayout(playback)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.scene)
        splitter.addWidget(sidebar)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([1100, 400])
        self.setCentralWidget(splitter)

        self.setStyleSheet("""
            QMainWindow, QWidget { background: #07101d; color: #d7e5f0; }
            QLabel#sectionTitle { color: #61e5e9; font-size: 15px; font-weight: bold; }
            QPushButton, QComboBox {
                background: #19374b; border: 1px solid #35556a;
                border-radius: 6px; padding: 8px; color: #e8f7ff;
            }
            QPushButton:hover { background: #23516c; }
            QSplitter::handle { background: #1d3146; }
        """)

        self.timer = QTimer(self)
        self.timer.setInterval(16)   # aim for ~60 Hz; actual FPS depends on VTK/driver
        self.timer.timeout.connect(self.tick)
        QTimer.singleShot(0, self.show_frame)

    def _summary(self, parameters: OrbitParameters) -> str:
        return (
            f"a = {parameters.semi_major_axis / 1000:,.0f} km     "
            f"e = {parameters.eccentricity:.2f}\n"
            f"i = {parameters.inclination * 180 / 3.141592653589793:.1f}°     "
            f"T = {self.orbit.period_s / 60:.1f} min"
        )

    def toggle_playback(self) -> None:
        self.playing = not self.playing
        self.play_button.setText("Ⅱ  Pause" if self.playing else "▶  Play")
        if self.playing:
            self.last_tick = time.perf_counter()
            self.timer.start()
        else:
            self.timer.stop()

    def seek_changed(self, value: int) -> None:
        self.phase = value / 1000.0
        self.last_tick = time.perf_counter()
        self.show_frame()

    def tick(self) -> None:
        now = time.perf_counter()
        elapsed = min(now - self.last_tick, 0.10)
        self.last_tick = now

        duration_s = float(self.duration.currentData())
        self.phase = (self.phase + elapsed / duration_s) % 1.0
        self.seek.blockSignals(True)
        self.seek.setValue(round(self.phase * 1000))
        self.seek.blockSignals(False)
        self.show_frame()

    def show_frame(self) -> None:
        position, radius, speed, t = self.orbit.sample(self.phase)
        self.scene.move_satellite(position)
        self.charts.set_time(t)
        self.telemetry.setText(
            f"t = {t / 60:.1f} min    "
            f"r = {radius:,.0f} km    "
            f"v = {speed:.2f} km/s"
        )

    def closeEvent(self, event) -> None:
        self.timer.stop()
        self.scene.shutdown()
        super().closeEvent(event)
