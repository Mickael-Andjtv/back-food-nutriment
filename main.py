from datetime import datetime
from fastapi import FastAPI, Depends
from typing import Annotated

from starlette.middleware.cors import CORSMiddleware

from database import create_table, select, extract
from contextlib import asynccontextmanager
from models import UserCreate, UserBack, UserDB, ScanBack, ScanBD
from dependance import SessionDep, ScanImage


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(lifespan=lifespan, title="Nutriment scan API",
              description="An API that scann a image for food or/and barcode to receive their nutriments")

origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://127.0.0.1:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post('/user/', response_model=UserBack, tags=["user"])
def sign_up(user: UserCreate, session: SessionDep):
    """
      sign-up  user.

      ## Body:
      {
          "name": "Rakoto",
          "email": "email@exemple.com",
          "password": "rakoto",
          "profile_image": "string here for now"
      }
      ```

      ## Response
      {
          "id": 1,
          "name": "Rakoto",
          "email": "email@exemple.com",
          "profile_image": "http://exemple.com/image.jpg"
      }
      ```

      - `name`, `email`, `profile_image` : required
      - `password` require but not returned
      """
    user = UserDB(**user.model_dump())
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


"""
    login()
    sendOTP(email)
"""


@app.post("/scan/image/{type}/{user_id}", response_model=ScanBack, tags=["scan"])
async def scan_image(scan: Annotated[ScanImage, Depends()]):
    """
       Scanning a food image

       ## path params :
       - `type`: must be `"image"`
       - `user_id`: ID of existing user : (for now :(!)

       ## Form multipart/form-data :
       - `file`: file image (format JPG, JPEG)


       ## response:
       {
           "id": 1,
           "type": "image",
           "nutrition": [
               "energy-kcal", "carbohydrates", "proteins", ...
           ]
       }
       ```

        NB:  150 requests FOR NOW SO SAVE THE REQUEST :)
       .
       """
    scan_db = scan.get_nutrition(await  scan.scan_image())
    scan.session.add(scan_db)
    scan.session.commit()
    scan.session.refresh(scan_db)
    return scan_db


@app.post("/scan/barcode/{type}/{user_id}", tags=["scan"], response_model=ScanBack)
async def scan_barcode(scan: Annotated[ScanImage, Depends()]):
    """
           Scanning a food image barcode

           ## path params :
           - `type`: must be `"code"`
           - `user_id`: ID of existing user : (for now :(!)

           ## Form multipart/form-data :
           - `file`: file image (format JPG, JPEG)


           ## response:
           {
               "id": 1,
               "type": "image",
               "nutrition": [
                   "energy-kcal", "carbohydrates", "proteins", ...
               ]
           }
           ```

            NB: PAY ATTENTION! ONLY 10 Request/seconde => IP BANNED SO BE CAREFUL PLEASE :(
           .
           """
    scan_bd = scan.get_nutrition(await scan.scan_code_bar())
    scan.session.add(scan_bd)
    scan.session.commit()
    scan.session.refresh(scan_bd)
    return scan_bd


@app.get('/history/last/month/{user_id}', response_model=list[ScanBack], tags=["scan"])
async def get_history_last_month(user_id: int, session: SessionDep):
    """
    get historic for a user in current month
    ## path params:
    - `user_id`: integer (must exist)

    ## response:
     `[
        {
               "id": 1,
               "type": "image",
               "nutrition": [
                   "energy-kcal", "carbohydrates", "proteins", ...
               ]
           },
           .....
    ]`

    ```

     NB: DON'T WAST A LOT PLEASE

     `

    """
    date = datetime.now()
    month = date.month
    year = date.year
    statement = select(ScanBD).where(extract('month', ScanBD.date) == month, extract('year', ScanBD.date) == year)
    results = session.exec(statement)
    return results


@app.get("/")
def read_root():
    return {"Hello": "World"}
