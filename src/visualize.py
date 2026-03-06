"""Visualization utilities for density maps."""

from __future__ import annotations

from pathlib import Path

import folium
import geopandas as gpd
import numpy as np
from branca.colormap import linear


def create_density_map(
    grid: gpd.GeoDataFrame,
    center: tuple[float, float] = (36.75, 3.05),
    zoom: int = 12,
) -> folium.Map:
    """Create an interactive Folium choropleth of building density.

    Parameters
    ----------
    grid : gpd.GeoDataFrame
        Grid with `density_per_km2` column, in EPSG:4326.
    center : tuple
        Map centre (lat, lon).
    zoom : int
        Initial zoom level.

    Returns
    -------
    folium.Map
    """
    m = folium.Map(location=center, zoom_start=zoom, tiles="CartoDB positron")

    vmax = grid["density_per_km2"].quantile(0.95)
    colormap = linear.YlOrRd_09.scale(0, vmax)
    colormap.caption = "Buildings / km²"
    colormap.add_to(m)

    for _, row in grid.iterrows():
        if row["count"] == 0:
            continue
        geojson = folium.GeoJson(
            row.geometry.__geo_interface__,
            style_function=lambda feat, val=row["density_per_km2"]: {
                "fillColor": colormap(min(val, vmax)),
                "color": "#333",
                "weight": 0.3,
                "fillOpacity": 0.7,
            },
        )
        folium.Tooltip(f"Density: {row['density_per_km2']:.0f}/km²").add_to(geojson)
        geojson.add_to(m)

    return m


def save_map(m: folium.Map, path: str | Path = "outputs/density_map.html") -> None:
    """Save map to HTML."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    m.save(str(path))


def create_static_plot(grid: gpd.GeoDataFrame, out_path: str | Path = "outputs/density.png") -> None:
    """Save a static matplotlib density plot."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    grid.plot(column="density_per_km2", cmap="YlOrRd", legend=True, ax=ax, edgecolor="#ccc", linewidth=0.2)
    ax.set_title("Building Density — Algiers", fontsize=14)
    ax.set_axis_off()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
