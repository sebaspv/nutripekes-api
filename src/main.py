from contextlib import asynccontextmanager

import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis_om import Migrator

from .api import parental_info, recipes


@asynccontextmanager
async def lifespan(app: FastAPI):
    Migrator().run()
    yield


app = FastAPI(lifespan = lifespan)

app.include_router(parental_info.router)
app.include_router(recipes.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Hola :)"}
