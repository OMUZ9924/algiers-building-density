"""Create spatial grids and compute density statistics."""

from __future__ import annotations

import geopandas as gpd
import numpy as np
from shapely.geometry import box


def create_grid(
    bounds: tuple[float, float, float, float],
    cell_size: float = 500.0,
    crs: str = "EPSG:32631",
) -> gpd.GeoDataFrame:
    """Generate a rectangular grid over the study area.

    Parameters
    ----------
    bounds : tuple
        (minx, miny, maxx, maxy) in projected CRS.
    cell_size : float
        Grid cell size in metres.
    crs : str
        Coordinate reference system.

    Returns
    -------
    gpd.GeoDataFrame
        Grid cells as polygons.
    """
    minx, miny, maxx, maxy = bounds
    xs = np.arange(minx, maxx, cell_size)
    ys = np.arange(miny, maxy, cell_size)

    cells = []
    for x in xs:
        for y in ys:
            cells.append(box(x, y, x + cell_size, y + cell_size))

    return gpd.GeoDataFrame(geometry=cells, crs=crs)


def compute_density(
    grid: gpd.GeoDataFrame,
    buildings: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    """Count buildings per grid cell and compute density.

    Parameters
    ----------
    grid : gpd.GeoDataFrame
        Grid cells (projected CRS).
    buildings : gpd.GeoDataFrame
        Building footprints (will be reprojected to match grid).

    Returns
    -------
    gpd.GeoDataFrame
        Grid with `count` and `density_per_km2` columns.
    """
    bldg = buildings.to_crs(grid.crs)
    joined = gpd.sjoin(bldg, grid, how="inner", predicate="within")
    counts = joined.groupby("index_right").size().rename("count")

    grid = grid.copy()
    grid["count"] = grid.index.map(counts).fillna(0).astype(int)
    cell_area_km2 = (grid.geometry.area / 1e6).values
    grid["density_per_km2"] = grid["count"] / np.maximum(cell_area_km2, 1e-6)
    return grid


def classify_density(grid: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Add a categorical density label."""
    grid = grid.copy()
    bins = [0, 100, 500, 1500, float("inf")]
    labels = ["Low", "Medium", "High", "Very High"]
    grid["category"] = pd.cut(grid["density_per_km2"], bins=bins, labels=labels)
    return grid


if __name__ == "__main__":
    import pandas as pd

    print("Grid module ready.")
