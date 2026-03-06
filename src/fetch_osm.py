"""Fetch building footprints from OpenStreetMap via Overpass API."""

from __future__ import annotations

import geopandas as gpd
import requests
from shapely.geometry import shape


OVERPASS_URL = "https://overpass-api.de/api/interpreter"

ALGIERS_BBOX = (36.68, 2.95, 36.82, 3.15)


def fetch_buildings(bbox: tuple[float, float, float, float] = ALGIERS_BBOX) -> gpd.GeoDataFrame:
    """Download building footprints within a bounding box.

    Parameters
    ----------
    bbox : tuple
        (south, west, north, east) in WGS-84.

    Returns
    -------
    gpd.GeoDataFrame
        Building polygons with area in m².
    """
    south, west, north, east = bbox
    query = f"""
    [out:json][timeout:120];
    way["building"]({south},{west},{north},{east});
    out geom;
    """
    resp = requests.get(OVERPASS_URL, params={"data": query}, timeout=180)
    resp.raise_for_status()
    data = resp.json()

    features = []
    for el in data.get("elements", []):
        if el.get("type") != "way" or "geometry" not in el:
            continue
        coords = [(pt["lon"], pt["lat"]) for pt in el["geometry"]]
        if len(coords) < 4:
            continue
        geom = {"type": "Polygon", "coordinates": [coords]}
        features.append(
            {
                "geometry": shape(geom),
                "osm_id": el["id"],
                "building_type": el.get("tags", {}).get("building", "yes"),
            }
        )

    gdf = gpd.GeoDataFrame(features, crs="EPSG:4326")
    if not gdf.empty:
        gdf_proj = gdf.to_crs(epsg=32631)
        gdf["area_m2"] = gdf_proj.geometry.area
    return gdf


if __name__ == "__main__":
    gdf = fetch_buildings()
    print(f"Fetched {len(gdf)} buildings")
    gdf.to_file("data/buildings.geojson", driver="GeoJSON")
