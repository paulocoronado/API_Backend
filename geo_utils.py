from typing import Any, Dict, List

def geojson_polygon_to_esri_polygon(geojson_geom: Dict[str, Any], wkid: int = 4326) -> Dict[str, Any]:
    """
    Convierte geometría GeoJSON (Polygon / MultiPolygon) a ESRI JSON polygon:
      { "rings": [...], "spatialReference": {"wkid": 4326} }
    """
    gtype = geojson_geom.get("type")
    coords = geojson_geom.get("coordinates")

    if gtype not in ("Polygon", "MultiPolygon"):
        raise ValueError(f"Se esperaba Polygon o MultiPolygon, llegó: {gtype}")

    rings: List[List[List[float]]] = []

    if gtype == "Polygon":
        # coords: [ ring1, ring2, ... ] donde ring = [[x,y], [x,y], ...]
        for ring in coords:
            rings.append([[float(x), float(y)] for x, y in ring])

    if gtype == "MultiPolygon":
        # coords: [ polygon1, polygon2, ... ] donde polygon = [ ring1, ring2, ... ]
        for polygon in coords:
            for ring in polygon:
                rings.append([[float(x), float(y)] for x, y in ring])

    return {"rings": rings, "spatialReference": {"wkid": wkid}}
