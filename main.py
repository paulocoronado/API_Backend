import gzip
import json
from io import BytesIO
from typing import Optional, Dict, Any, List

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from db import get_db
from models import Localidad, Barrio
from geo_utils import geojson_polygon_to_esri_polygon
from jbb_service import iter_geojson_featurecollections

app = FastAPI(title="API Arbolado Urbano (JBB)")

def _get_geom_geojson(db: Session, localidad: str, barrio: Optional[str]) -> Dict[str, Any]:
    loc = db.scalar(
        select(Localidad).where(func.lower(Localidad.nombre) == func.lower(localidad))
    )
    if not loc:
        raise HTTPException(status_code=404, detail=f"Localidad no encontrada: {localidad}")

    if barrio:
        bar = db.scalar(
            select(Barrio)
            .where(Barrio.localidad_id == loc.id)
            .where(func.lower(Barrio.nombre) == func.lower(barrio))
        )
        if not bar:
            raise HTTPException(status_code=404, detail=f"Barrio no encontrado en {localidad}: {barrio}")

        geom_geojson_str = db.scalar(select(func.ST_AsGeoJSON(bar.geom)))
        return json.loads(geom_geojson_str)

    # Si no hay barrio: usar polígono de la localidad
    geom_geojson_str = db.scalar(select(func.ST_AsGeoJSON(loc.geom)))
    return json.loads(geom_geojson_str)

@app.get("/arbolado.geojson.gz")
def descargar_arbolado(
    localidad: str,
    barrio: Optional[str] = None,
    db: Session = Depends(get_db),
):
    geom_geojson = _get_geom_geojson(db, localidad=localidad, barrio=barrio)
    esri_poly = geojson_polygon_to_esri_polygon(geom_geojson, wkid=4326)

    # Stream gzip: vamos escribiendo un FeatureCollection consolidado “a mano”
    # para no cargar todo en memoria.
    def gzip_stream():
        buf = BytesIO()
        gz = gzip.GzipFile(fileobj=buf, mode="wb")

        # Abrimos el FeatureCollection
        gz.write(b'{"type":"FeatureCollection","features":[')

        first = True
        for fc in iter_geojson_featurecollections(esri_poly, batch_size=2000):
            features: List[Dict[str, Any]] = fc.get("features", [])
            for feat in features:
                if not first:
                    gz.write(b",")
                else:
                    first = False
                gz.write(json.dumps(feat, ensure_ascii=False).encode("utf-8"))

        gz.write(b"]}")
        gz.close()

        buf.seek(0)
        yield from [buf.read()]

    filename = f"arbolado_{localidad}" + (f"_{barrio}" if barrio else "") + ".geojson.gz"

    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Content-Encoding": "gzip",
    }
    return StreamingResponse(gzip_stream(), media_type="application/geo+json", headers=headers)
