"""Shared numerical and map helpers for the figure scripts."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch


def winsor(series: pd.Series, lo: float = 0.01, hi: float = 0.99) -> pd.Series:
    series = pd.Series(series, dtype=float)
    return series.clip(series.quantile(lo), series.quantile(hi))


def equal_earth_project(lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    lon_rad = np.radians(lon.astype(float))
    lat_rad = np.radians(lat.astype(float))
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    theta = np.arcsin((math.sqrt(3) / 2) * np.sin(lat_rad))
    denom = 3 * (a1 + 3 * a2 * theta**2 + theta**6 * (7 * a3 + 9 * a4 * theta**2))
    x = 2 * math.sqrt(3) * lon_rad * np.cos(theta) / denom
    y = theta * (a1 + a2 * theta**2 + theta**6 * (a3 + a4 * theta**2))
    return x, y


def geometry_to_rings(geometry: dict) -> list[np.ndarray]:
    geom_type = geometry.get("type")
    coords = geometry.get("coordinates", [])
    rings: list[np.ndarray] = []
    if geom_type == "Polygon" and coords:
        rings.append(np.asarray(coords[0], dtype=float))
    elif geom_type == "MultiPolygon":
        for polygon in coords:
            if polygon:
                rings.append(np.asarray(polygon[0], dtype=float))
    return rings


def build_path_patch(
    rings: list[np.ndarray], facecolor, edgecolor, linewidth, zorder=1, alpha=1.0
) -> PathPatch:
    vertices: list[tuple[float, float]] = []
    codes: list[int] = []
    for ring in rings:
        x, y = equal_earth_project(ring[:, 0], ring[:, 1])
        if len(x) < 3:
            continue
        verts = np.column_stack([x, y])
        codes.extend(
            [MplPath.MOVETO]
            + [MplPath.LINETO] * (len(verts) - 1)
            + [MplPath.CLOSEPOLY]
        )
        vertices.extend(map(tuple, verts))
        vertices.append(tuple(verts[0]))
    return PathPatch(
        MplPath(vertices, codes),
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
        alpha=alpha,
        zorder=zorder,
        joinstyle="round",
        capstyle="round",
    )


ANGLO = {"United States of America", "Canada", "United Kingdom", "Ireland", "Australia", "New Zealand"}
LATIN = {
    "Mexico", "Guatemala", "Belize", "Honduras", "El Salvador", "Nicaragua", "Costa Rica", "Panama",
    "Cuba", "Jamaica", "Haiti", "Dominican Rep.", "Puerto Rico", "Trinidad and Tobago", "Bahamas",
    "Barbados", "Colombia", "Venezuela", "Guyana", "Suriname", "Ecuador", "Peru", "Brazil",
    "Bolivia", "Paraguay", "Chile", "Argentina", "Uruguay",
}
MIDDLE_EAST = {
    "Turkey", "Cyprus", "N. Cyprus", "Syria", "Lebanon", "Israel", "Palestine", "Jordan", "Iraq",
    "Iran", "Saudi Arabia", "Yemen", "Oman", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait",
    "Armenia", "Azerbaijan", "Georgia",
}


def classify_country(props: dict) -> str | None:
    name = props.get("NAME_EN") or props.get("NAME") or ""
    continent = props.get("CONTINENT") or ""
    subregion = props.get("SUBREGION") or ""
    if name in ANGLO:
        return "Anglo-American"
    if continent == "Europe" and name not in {"United Kingdom", "Ireland", "Russia"}:
        return "Continental European"
    if name in LATIN or continent == "South America":
        return "Latin American"
    if continent == "Africa" or name in MIDDLE_EAST:
        return "African/Middle Eastern"
    if continent == "Asia" and name not in MIDDLE_EAST:
        return "Asian"
    if continent == "North America" and subregion in {"Central America", "Caribbean"}:
        return "Latin American"
    return None
