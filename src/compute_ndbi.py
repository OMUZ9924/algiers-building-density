"""Compute Normalized Difference Built-up Index from Sentinel-2."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_bounds


def compute_ndbi(swir_path: str | Path, nir_path: str | Path) -> np.ndarray:
    """Compute NDBI = (SWIR - NIR) / (SWIR + NIR).

    Parameters
    ----------
    swir_path : path
        Sentinel-2 Band 11 (SWIR, 1610 nm).
    nir_path : path
        Sentinel-2 Band 8 (NIR, 842 nm).

    Returns
    -------
    np.ndarray
        NDBI values in [-1, 1].
    """
    with rasterio.open(swir_path) as src:
        swir = src.read(1).astype(np.float32)
        profile = src.profile.copy()

    with rasterio.open(nir_path) as src:
        nir = src.read(1).astype(np.float32)

    denom = swir + nir
    ndbi = np.where(denom > 0, (swir - nir) / denom, 0.0)
    return ndbi, profile


def save_ndbi(ndbi: np.ndarray, profile: dict, out_path: str | Path) -> None:
    """Save NDBI raster to GeoTIFF."""
    profile.update(dtype="float32", count=1, compress="deflate")
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(ndbi.astype(np.float32), 1)


def classify_builtup(ndbi: np.ndarray, threshold: float = 0.0) -> np.ndarray:
    """Binary classification: built-up where NDBI > threshold."""
    return (ndbi > threshold).astype(np.uint8)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python compute_ndbi.py <B11.tif> <B08.tif>")
        sys.exit(1)
    ndbi, prof = compute_ndbi(sys.argv[1], sys.argv[2])
    save_ndbi(ndbi, prof, "data/ndbi.tif")
    print(f"NDBI range: [{ndbi.min():.3f}, {ndbi.max():.3f}]")
