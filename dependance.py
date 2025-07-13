from typing import Annotated
import numpy as np
from pyzbar.pyzbar import decode
import cv2
from fastapi import Depends, UploadFile, HTTPException, status
from database import Session, get_session
from models import ScanCreate, ScanBD
from nutrition import get_nutrition, get_nutrition_barcode
import requests
import os
from dotenv import load_dotenv
load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
headers = {"Authorization": f"Bearer {API_TOKEN}"}

SessionDep = Annotated[Session, Depends(get_session)]


class ScanImage:
    def __init__(self, scan: Annotated[ScanCreate, Depends()], file: UploadFile, session: SessionDep):
        self.scan = scan
        self.file = file
        self.session = session

    async def scan_image(self):
        api_url = 'https://api.logmeal.es/v2'
        endpoint = '/image/recognition/complete'
        content_file = await  self.file.read()
        response = requests.post(api_url + endpoint, files={'image': (self.file.filename, content_file)},
                                 headers=headers)
        resp = response.json()
        name: str = resp['recognition_results'][0]['name']
        return name

    async def scan_code_bar(self):
        file_bytes = await self.file.read()
        array_file = np.frombuffer(file_bytes, np.uint8)
        image = cv2.imdecode(array_file, cv2.IMREAD_COLOR)
        barcode = decode(image)
        if not barcode:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No barcode :(")
        return barcode[0].data.decode('utf-8')

    def get_nutrition(self, option: str):
        if not option.isdigit():
            nutrition = get_nutrition(option)
            return ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
        nutrition = get_nutrition_barcode(option)
        return ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
