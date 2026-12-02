# HarmoniaMundi – PyVista visualizer

This replaces the previous Plotly / HTML / WebEngine visualization.

## Layout

- `main.py`: creates the Qt application
- `orbit.py`: uses the native HarmoniaMundi nanobind extension for orbital computations
- `scene.py`: PyVista + PyVistaQt 3D Earth and orbital trajectory
- `charts.py`: PyQtGraph orbital plots
- `window.py`: controls, timer, and frame-independent animation

## Install and run

From the `Celestial` repo root:

```bash
source .venv/bin/activate
python -m pip install -r Kepler/python/visualization/requirements.txt
cmake -S Kepler -B build -DBUILD_PYTHON_BINDINGS=ON
cmake --build build -j
PYTHONPATH="$PWD/build/python" python Kepler/python/visualization/main.py
```

The 3D Earth texture is included in PyVista's example assets and does not require the prior GeoJSON file, Pillow, Plotly or Qt WebEngine.

Only elliptic two-body orbits are supported. The Earth is fixed in the inertial display and the satellite marker's size is exaggerated for visibility. No perturbations, oblateness or Earth rotation are modeled.

Mouse controls: drag to orbit the camera and wheel to zoom. Play/Pause, time slider, and orbit playback duration are on the right.
