from fastapi import  FastAPI, Depends, HTTPException, Query, UploadFile
from typing import  Annotated
from database import  get_session,Session, create_table
from contextlib import  asynccontextmanager
from models import UserCreate, UserBack, UserDB, ScanBD, ScanCreate, ScanBack
import requests

API_TOKEN = "249676835913ccd66007f73d804c7eaabae1c1a6"
headers = {"Authorization": f"Bearer {API_TOKEN}"}

SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield

app = FastAPI(lifespan=lifespan)


def get_nutriments(name):
    url =   url = "https://world.openfoodfacts.org/cgi/search.pl"
    params = {
        "search_terms": name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "fields":"nutriments",
        "page_size":1,
    }
    res = requests.get(url, params=params)
    data = res.json()
    return data["products"][0]['nutriments']


@app.post('/user/', response_model=UserBack)
def create_user(user: UserCreate, session: SessionDep) :
    user = UserDB(**user.model_dump())
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@app.post("/scan/image/{type}/{user_id}", response_model=ScanBack)
async  def scan_image(session: SessionDep, file: UploadFile, scan: Annotated[ScanCreate, Depends()]):
    api_url = 'https://api.logmeal.es/v2'
    endpoint = '/image/recognition/complete'
    content_file = await  file.read()
    response = requests.post(api_url+endpoint, files={'image': (file.filename, content_file)},
                             headers=headers)
    resp = response.json()
    name = resp['recognition_results'][0]['name']

    nutriments = get_nutriments(name)
    scan_dict = {**scan.model_dump(), "nutrition":nutriments}
    scan_db = ScanBD(**scan_dict)
    session.add(scan_db)
    session.commit()
    session.refresh(scan_db)
    return scan_db


