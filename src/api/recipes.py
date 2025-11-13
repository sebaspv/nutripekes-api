import asyncio
from typing import List, Optional, Tuple
import os
from uuid import uuid4

import boto3
from fastapi import APIRouter, File, HTTPException, UploadFile, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from redis.exceptions import ResponseError
from redis_om import Migrator

from ..models.food import Recipe

router = APIRouter()

R2_ENDPOINT = os.getenv("R2_ENDPOINT")
R2_ACCESS_KEY = os.getenv("R2_ACCESS_KEY")
R2_SECRET_KEY = os.getenv("R2_SECRET_KEY")
R2_BUCKET = os.getenv("R2_BUCKET")
R2_DEV_URL = os.getenv("R2_DEV_URL")
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10MB

r2_client = boto3.client(
    "s3",
    endpoint_url=R2_ENDPOINT,
    aws_access_key_id=R2_ACCESS_KEY,
    aws_secret_access_key=R2_SECRET_KEY,
    region_name="auto",
)


class ImageRequest(BaseModel):
    filename: str
    content_type: str


def _upload_to_r2_sync(key: str, contents: bytes, content_type: Optional[str]) -> str:
    r2_client.put_object(
        Bucket=R2_BUCKET,
        Key=key,
        Body=contents,
        ContentType=content_type or "application/octet-stream",
        CacheControl="public, max-age=31536000, immutable",
    )
    return f"{R2_ENDPOINT}/{R2_BUCKET}/{key}"


@router.post("/recetas/new", status_code=201, tags=["recetas"])
async def create_receta(titulo: str, instrucciones: str, ingredientes: List[str], file: UploadFile = File(...)):
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=415, detail=f"tipo de archivo no soportado: {file.content_type}"
        )

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="archivo vacio")

    if len(contents) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=413, detail=f"imagen demasiado grande, debe ser menor a 10Mb"
        )

    # upload to r2
    key = f"recipes/{uuid4()}-{file.filename}"
    try:
        r2_url = await asyncio.to_thread(
            _upload_to_r2_sync, key, contents, file.content_type
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"no se pudo subir a R2: {e}")
    
    r2_url = R2_DEV_URL + key[8:]
    recipe = Recipe(
        name=titulo,
        ingredients=ingredientes,
        img_url=r2_url,
        instructions=instrucciones,
    )
    recipe.save()

    return JSONResponse(status_code=201, content={"id": recipe.pk, "img_url": r2_url})


@router.get("/recetas", tags=["recetas"])
def get_recipe():
    try:
        r = Recipe.find().all()
        for rec in r:
            rec["ingredients"] = rec["ingredients"][0].split(",")
    except ResponseError:
        raise
    return r

@router.delete("/recetas/delete", tags=["recetas"])
async def remove_receta(nombre: str = Query(...)):
    try:
        deleted = Recipe.find(Recipe.name == nombre).delete()
    except ResponseError:
        raise
    return {"removidos": deleted}
