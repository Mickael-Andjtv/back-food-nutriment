from fastapi import  FastAPI, Depends, HTTPException, Query, UploadFile
from typing import  Annotated
from database import  get_session,Session, create_table
from contextlib import  asynccontextmanager
from models import UserCreate, UserBack, UserDB, ScanBD, ScanCreate, ScanBack, Type
import  requests
from  nutrition import  get_nutriments

API_TOKEN = "249676835913ccd66007f73d804c7eaabae1c1a6"
headers = {"Authorization": f"Bearer {API_TOKEN}"}

SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield

app = FastAPI(lifespan=lifespan)


@app.post('/user/', response_model=UserBack)
def create_user(user: UserCreate, session: SessionDep) :
    user = UserDB(**user.model_dump())
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

class ScanImage:
    def __init__(self, scan: Annotated[ScanCreate, Depends()], file: UploadFile, session: SessionDep):
        self.scan = scan
        self.file = file
        self.session = session

    async  def scan_image(self):
        api_url = 'https://api.logmeal.es/v2'
        endpoint = '/image/recognition/complete'
        content_file = await  self.file.read()
        response = requests.post(api_url+endpoint, files={'image': (self.file.filename, content_file)}, headers=headers)
        resp = response.json()
        name :str = resp['recognition_results'][0]['name']
        return name

    def get_nutrition(self, option: str):
        if not option.isdigit():
            nutrition = get_nutriments(option)
            return  ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
        return {}



@app.post("/scan/image/{type}/{user_id}")
async  def scan_image(scan: Annotated[ScanImage, Depends()]):
    scan_db = scan.get_nutrition(await  scan.scan_image())
    scan.session.add(scan_db)
    scan.session.commit()
    scan.session.refresh(scan_db)
    return scan_db


