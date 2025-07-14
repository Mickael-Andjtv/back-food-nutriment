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


def get_nutrition_barcode(barcode: str):
    url = f"https://world.openfoodfacts.net/api/v2/product/{barcode}"
    params = {
        "fields": "product_name,nutriments"
    }
    res = requests.get(url, params=params)
    data = res.json()
    return {"product_name": data["product"]['product_name'], "nutriments": data["product"]['nutriments']}
