"""Keplerian orbit sampling through the HarmoniaMundi C++ extension."""

from dataclasses import dataclass
import math

import numpy as np
import HarmoniaMundi as hm


MU_EARTH = 3.986004418e14       # m^3 / s^2
EARTH_RADIUS_KM = 6371.0        # km
ORBIT_SAMPLES = 720


@dataclass(frozen=True)
class OrbitParameters:
    """Elliptic Keplerian elements. Lengths in metres; angles in radians."""

    semi_major_axis: float = 12_000_000.0
    eccentricity: float = 0.25
    inclination: float = 0.65
    ascending_node: float = 0.4
    periapsis_argument: float = 0.8
    initial_true_anomaly: float = 0.0


@dataclass(frozen=True)
class OrbitData:
    """One orbital period sampled at equally spaced times, in km and seconds."""

    times_s: np.ndarray
    positions_km: np.ndarray
    radius_km: np.ndarray
    speed_km_s: np.ndarray
    period_s: float

    def sample(self, phase: float) -> tuple[np.ndarray, float, float, float]:
        """Interpolate (position, radius, speed, time) at phase in [0, 1]."""
        phase = max(0.0, min(1.0, phase))
        index_float = phase * (len(self.times_s) - 1)
        index = min(int(index_float), len(self.times_s) - 2)
        alpha = index_float - index

        position = (1 - alpha) * self.positions_km[index] + alpha * self.positions_km[index + 1]
        radius = (1 - alpha) * self.radius_km[index] + alpha * self.radius_km[index + 1]
        speed = (1 - alpha) * self.speed_km_s[index] + alpha * self.speed_km_s[index + 1]
        return position, float(radius), float(speed), phase * self.period_s


def calculate_orbit(parameters: OrbitParameters, samples: int = ORBIT_SAMPLES) -> OrbitData:
    """Compute an elliptic orbit via the project's C++ nanobind functions."""
    a = parameters.semi_major_axis
    e = parameters.eccentricity

    if not math.isfinite(a) or not math.isfinite(e) or a <= 0 or not 0 <= e < 1:
        raise ValueError("An elliptic orbit requires finite a > 0 and 0 <= e < 1")
    if a * (1 - e) <= EARTH_RADIUS_KM * 1000:
        raise ValueError("Periapsis is inside the Earth")
    if samples < 3:
        raise ValueError("At least 3 samples are required")

    elements = hm.Keplerian()
    elements.a = a
    elements.e = e
    elements.i = parameters.inclination
    elements.Omega = parameters.ascending_node
    elements.w = parameters.periapsis_argument

    mean_motion = math.sqrt(MU_EARTH / a**3)
    period_s = 2 * math.pi / mean_motion
    E0 = hm.true_to_eccentric(parameters.initial_true_anomaly, e)
    M0 = E0 - e * math.sin(E0)

    times_s = np.linspace(0.0, period_s, samples)
    positions_km = np.empty((samples, 3), dtype=float)
    speed_km_s = np.empty(samples, dtype=float)

    for k, t in enumerate(times_s):
        E = hm.solve_kepler_equation(M0 + mean_motion * t, e)
        elements.nu = hm.eccentric_to_true(E, e)
        state = hm.keplerian_to_cartesian(elements, MU_EARTH)

        positions_km[k] = np.asarray(state.r, dtype=float) / 1000.0
        speed_km_s[k] = np.linalg.norm(np.asarray(state.v, dtype=float)) / 1000.0

    return OrbitData(
        times_s=times_s,
        positions_km=positions_km,
        radius_km=np.linalg.norm(positions_km, axis=1),
        speed_km_s=speed_km_s,
        period_s=period_s,
    )
