from typing import Annotated
from fastapi import Depends, UploadFile, HTTPException, status
from database import Session, get_session
from models import ScanCreate, ScanBD
from nutrition import get_nutrition, get_nutrition_barcode
import requests
import os
from dotenv import load_dotenv
import cloudmersive_barcode_api_client
from cloudmersive_barcode_api_client.rest import ApiException
import tempfile

load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
BARCODE_API_KEY = os.getenv("API_TOKEN_CLOUD")
headers = {"Authorization": f"Bearer {API_TOKEN}"}

api_instance = cloudmersive_barcode_api_client.BarcodeScanApi()
api_instance.api_client.configuration.api_key = {}
api_instance.api_client.configuration.api_key['Apikey'] = BARCODE_API_KEY

SessionDep = Annotated[Session, Depends(get_session)]


class ScanImage:
    def __init__(self, scan: Annotated[ScanCreate, Depends()], file: UploadFile, session: SessionDep):
        self.scan = scan
        self.file = file
        self.session = session
        self.image_bytes = None

    async def load_image_bytes(self):
        if self.image_bytes is None:
            self.image_bytes = await self.file.read()
        return self.image_bytes

    async def scan_image(self):
        api_url = 'https://api.logmeal.es/v2'
        endpoint = '/image/recognition/complete'
        content_file = await  self.load_image_bytes()
        response = requests.post(api_url + endpoint, files={'image': (self.file.filename, content_file)},
                                 headers=headers)
        resp = response.json()
        if 'recognition_results' not in resp:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=resp)
        name: str = resp['recognition_results'][0]['name']
        return name

    async def scan_code_bar(self):
        image_bytes = await self.load_image_bytes()

        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(image_bytes)
            temp_file_path = temp_file.name

        try:
            api_response = api_instance.barcode_scan_image(image_file=temp_file_path)
            print(api_response.raw_text)
            return api_response.raw_text

        except ApiException as e:
            print(f"Erreur lors de l'appel API Cloudmersive : {e}")
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE,
                                detail="Error scan code bar.")
        except Exception as e:
            print(f"Erreur inattendue : {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Erreur interne du serveur.")
        finally:
            os.unlink(temp_file_path)

    def get_nutrition(self, option: str):
        if not option.isdigit():
            nutrition = get_nutrition(option)
            return ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
        nutrition = get_nutrition_barcode(option)
        return ScanBD(**{**self.scan.model_dump(), "nutrition": nutrition})
