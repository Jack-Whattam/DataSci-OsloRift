"""Crystal settling in melt (Stokes' law and drag-coefficient methods) for MCS phase data.

Input DataFrames need columns: 'Temp', 'Melt_D' (g/cc), 'Melt_Viscosity' (log10 poise),
plus a phase density column (g/cc).
"""
import math

import numpy as np
import pandas as pd
from scipy.interpolate import interp1d

G = 9.8  # m/s^2


# --- Unit conversions ---
def log10_poise_to_pa_s(log10_poise):
    return (10 ** log10_poise) * 0.1


def g_per_cc_to_kg_per_m3(density):
    return density * 1000


def m_per_s_to_cm_per_h(v):
    return v * 100 * 3600


# --- Velocity laws ---
def stokes_velocity(radius, particle_density, fluid_density, fluid_viscosity):
    """Stokes settling velocity (m/s). SI inputs: m, kg/m3, kg/m3, Pa.s."""
    return (2 / 9) * (radius ** 2) * (particle_density - fluid_density) * G / fluid_viscosity


def drag_coefficient(re):
    """Drag coefficient from Reynolds number (piecewise approximation)."""
    if re == 0:
        return float('inf')
    if re < 0.01:
        return 24 / re
    if re < 1:
        return 24 / re * (1 + 0.14 * re ** 0.65)
    if re < 1000:
        return 0.4
    return 0.19


def drag_velocity(radius, particle_density, fluid_density, fluid_viscosity, iterations=10):
    """Settling velocity (m/s) from an iterated drag-coefficient balance. Negative = rising."""
    if any(p == 0 for p in (particle_density, fluid_density, fluid_viscosity)):
        return 0  # phase not present
    v = 0.01
    for _ in range(iterations):
        re = (2 * radius * fluid_density * v) / fluid_viscosity
        cd = drag_coefficient(abs(re))
        term = (4 * (particle_density - fluid_density) * G * radius) / (3 * cd * fluid_density)
        v = math.sqrt(max(term, 0))
    return v if particle_density > fluid_density else -v


# --- DataFrame wrappers (same outputs as the original Data_Manipulation functions) ---
def _rows(df, density_col):
    for _, row in df.iterrows():
        yield (row['Temp'],
               g_per_cc_to_kg_per_m3(row[density_col]),
               g_per_cc_to_kg_per_m3(row['Melt_D']),
               log10_poise_to_pa_s(row['Melt_Viscosity']))


def calculate_settling(df, phase_name, radius, density_col):
    """Stokes settling velocity per temperature step, in cm/h -> DataFrame[Temp, <phase>_settling]."""
    data = [[t, m_per_s_to_cm_per_h(stokes_velocity(radius, pd_, fd, mu))]
            for t, pd_, fd, mu in _rows(df, density_col)]
    return pd.DataFrame(data, columns=['Temp', f'{phase_name}_settling'])


def drag_coefficient_settling(df, phase_name, radius, density_col):
    """Drag-coefficient settling velocity per temperature step, in m/s -> DataFrame[Temp, <phase>_settling]."""
    data = [[t, drag_velocity(radius, pd_, fd, mu)] for t, pd_, fd, mu in _rows(df, density_col)]
    return pd.DataFrame(data, columns=['Temp', f'{phase_name}_settling'])


def interpolate_data(df, x_col, y_col, num_points=5, kind='cubic', n_out=10):
    """Smooth curve through `num_points` evenly spaced samples of (x_col, y_col).
    Duplicate x values are averaged. Returns (x_new, y_new) with `n_out` points."""
    df = df.dropna(subset=[x_col, y_col])
    grouped = df.groupby(x_col).mean().reset_index()
    if len(grouped) < num_points:
        print(f"Insufficient data points in {x_col} to select {num_points} points")
        return grouped[x_col].values, grouped[y_col].values
    idx = np.round(np.linspace(0, len(grouped) - 1, num_points)).astype(int)
    sampled = grouped.iloc[idx]
    f = interp1d(sampled[x_col], sampled[y_col], kind=kind)
    x_new = np.linspace(grouped[x_col].min(), grouped[x_col].max(), n_out)
    return x_new, f(x_new)
