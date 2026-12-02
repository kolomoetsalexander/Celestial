"""Launch the HarmoniaMundi orbital visualizer."""

import os
import sys

# pyvistaqt uses QtPy: select the same binding as our own PyQt6 widgets.
os.environ["QT_API"] = "pyqt6"

from PyQt6.QtWidgets import QApplication

from orbit import OrbitParameters, calculate_orbit
from window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    parameters = OrbitParameters()
    orbit = calculate_orbit(parameters)

    window = MainWindow(orbit, parameters)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
