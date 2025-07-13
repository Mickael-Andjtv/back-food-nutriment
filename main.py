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


app = FastAPI(lifespan=lifespan, title="Nutriment scan API", description="An API that scann a image for food or/and barcode to receive their nutriments")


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

        NB:  150 requests for now so please don't waste more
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

            NB: pay attention! only 10 Request/seconde => Ip Banned so be careful please :(
           .
           """
    scan_bd = scan.get_nutrition(await scan.scan_code_bar())
    scan.session.add(scan_bd)
    scan.session.commit()
    scan.session.refresh(scan_bd)
    return scan_bd


@app.get("/")
def read_root():
    return {"Hello": "World"}
