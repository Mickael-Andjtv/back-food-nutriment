import os

import requests
from dotenv import load_dotenv

load_dotenv()


def get_data(url: str, files: dict[str, bytes] | None = None):
    res = requests.get(url, headers={'X-Api-Key': os.getenv("API_TOKEN_NINJA")}) if not files else requests.post(url,
                                                                                                                 headers={
                                                                                                                     'X-Api-Key': os.getenv(
                                                                                                                         "API_TOKEN_NINJA")},
                                                                                                                 files=files)
    res.raise_for_status()
    return res.json()


def get_nutrition_image(name: str):
    data = get_data(f"https://api.calorieninjas.com/v1/nutrition?query={name}")
    return {"product_name": name,
            "nutriments": data.get('items', [])}


def get_nutrition_barcode(image: bytes):
    files = {"media": image}
    data = get_data('https://api.calorieninjas.com/v1/imagetextnutrition', files)
    return {"product_name": [i['name'] for i in data.get('items', "")], "nutriments": data.get('items', [])}
