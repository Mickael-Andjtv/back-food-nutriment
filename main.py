from fastapi import FastAPI, Depends
from typing import Annotated
from database import create_table
from contextlib import asynccontextmanager
from models import UserCreate, UserBack, UserDB, ScanBack
from dependance import SessionDep, ScanImage


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(lifespan=lifespan)


@app.post('/user/', response_model=UserBack, tags=["user"])
def sign_up(user: UserCreate, session: SessionDep):
    user = UserDB(**user.model_dump())
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@app.post("/scan/image/{type}/{user_id}", response_model=ScanBack, tags=["scan"])
async def scan_image(scan: Annotated[ScanImage, Depends()]):
    scan_db = scan.get_nutrition(await  scan.scan_image())
    scan.session.add(scan_db)
    scan.session.commit()
    scan.session.refresh(scan_db)
    return scan_db


@app.post("/scan/barcode/{type}/{user_id}", tags=["scan"], response_model=ScanBack)
async def scan_barcode(scan: Annotated[ScanImage, Depends()]):
    scan_bd = scan.get_nutrition(await scan.scan_code_bar())
    scan.session.add(scan_bd)
    scan.session.commit()
    scan.session.refresh(scan_bd)
    return scan_bd

@app.get("/")
def read_root():
    return {"Hello": "World"}