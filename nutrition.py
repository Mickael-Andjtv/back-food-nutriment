import requests
import os
from dotenv import load_dotenv

load_dotenv()


def get_nutrition_image(name: str):
    url = f"https://api.calorieninjas.com/v1/nutrition?query={name}"
    res = requests.get(url, headers={'X-Api-Key': os.getenv("API_TOKEN_NINJA")})
    data = res.json()
    return {"product_name": name,
            "nutriments": data.get('items', [])}


def get_nutrition_barcode(image: bytes):
    api_url = 'https://api.calorieninjas.com/v1/imagetextnutrition'
    files = {"media": image}
    res = requests.post(api_url, headers={'X-Api-Key': os.getenv("API_TOKEN_NINJA")}, files=files)
    data = res.json()
    return {"product_name": [i['name'] for i in data.get('items', "")], "nutriments": data.get('items', [])}
