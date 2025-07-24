import os
from typing import Annotated

import requests
from dotenv import load_dotenv
from fastapi import Depends, UploadFile, HTTPException, status

from database import Session, get_session
from models import ScanCreate, ScanBD
from nutrition import get_nutrition_image, get_nutrition_barcode

load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
headers = {"Authorization": f"Bearer {API_TOKEN}"}

SessionDep = Annotated[Session, Depends(get_session)]


class ScanImage:
    def __init__(
        self,
        scan: Annotated[ScanCreate, Depends()],
        file: UploadFile,
        session: SessionDep,
    ):
        self.scan = scan
        self.file = file
        self.session = session
        self.image_bytes = None

    async def load_image_bytes(self):
        if self.image_bytes is None:
            self.image_bytes = await self.file.read()
        return self.image_bytes

    async def scan_image(self):
        api_url = "https://api.logmeal.es/v2"
        endpoint = "/image/recognition/complete"
        content_file = await self.load_image_bytes()
        response = requests.post(
            api_url + endpoint,
            files={"image": (self.file.filename, content_file)},
            headers=headers,
        )
        response.raise_for_status()
        resp = response.json()
        if "recognition_results" not in resp:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=resp)
        name: str = resp["recognition_results"][0]["name"]
        return name

    async def scan_code_bar(self):
        return await self.load_image_bytes()

    def get_nutrition(self, option: str | bytes):
        if not isinstance(option, bytes):
            nutrition = get_nutrition_image(option)
            return ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
        nutrition = get_nutrition_barcode(option)
        return ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
