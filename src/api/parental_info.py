from typing import List, Tuple

from fastapi import APIRouter, Query
from redis.exceptions import ResponseError
from redis_om import Migrator

from ..models.info import Color, Tarjeta

router = APIRouter()


@router.get("/info", tags=["padres"])
async def get_info():
    try:
        return {"info": Tarjeta.find().all()}
    except ResponseError:
        raise


@router.post("/info/new", tags=["padres"])
async def add_tarjeta(titulo: str, contenido: List[Tuple[str, str]], color: Color):
    tarjeta = Tarjeta(title=titulo, content=contenido, color=color)
    tarjeta.save()
    return {"msg": "agregado"}


@router.delete("/info/delete", tags=["padres"])
async def remove_tarjeta(titulo: str = Query(...)):
    try:
        deleted = Tarjeta.find(Tarjeta.title == titulo).delete()
    except ResponseError:
        raise
    return {"removidos": deleted}
