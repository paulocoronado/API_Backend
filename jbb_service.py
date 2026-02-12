import json
import math
import requests
from typing import Dict, Any, List, Iterable

JBB_QUERY_URL = "https://geoportal.jbb.gov.co/agc/rest/services/JBB/CensoArbol_v0/MapServer/0/query"

def _request_json(params: Dict[str, Any], timeout: int = 120) -> Dict[str, Any]:
    r = requests.get(JBB_QUERY_URL, params=params, timeout=timeout)
    r.raise_for_status()
    return r.json()

def fetch_object_ids(esri_polygon: Dict[str, Any]) -> List[int]:
    params = {
        "f": "json",
        "where": "1=1",
        "returnIdsOnly": "true",
        "geometry": json.dumps(esri_polygon),
        "geometryType": "esriGeometryPolygon",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
    }
    data = _request_json(params)
    # ArcGIS: objectIds puede venir como null si no hay resultados
    return data.get("objectIds") or []

def fetch_geojson_by_objectids(object_ids: List[int], out_fields: str = "*") -> Dict[str, Any]:
    params = {
        "f": "geojson",
        "objectIds": ",".join(map(str, object_ids)),
        "outFields": out_fields,
        "returnGeometry": "true",
        "outSR": "4326",
    }
    r = requests.get(JBB_QUERY_URL, params=params, timeout=180)
    r.raise_for_status()
    return r.json()

def iter_geojson_featurecollections(esri_polygon: Dict[str, Any], batch_size: int = 2000) -> Iterable[Dict[str, Any]]:
    """
    Genera FeatureCollections en lotes para no reventar memoria.
    """
    ids = fetch_object_ids(esri_polygon)
    if not ids:
        yield {"type": "FeatureCollection", "features": []}
        return

    total = len(ids)
    batches = math.ceil(total / batch_size)

    for i in range(batches):
        chunk = ids[i * batch_size : (i + 1) * batch_size]
        yield fetch_geojson_by_objectids(chunk)
