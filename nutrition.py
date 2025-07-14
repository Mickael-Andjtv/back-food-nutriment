import requests


def get_nutrition(name: str):
    url = "https://world.openfoodfacts.org/cgi/search.pl"
    params = {
        "search_terms": name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        # "fields": "product_name,nutriments",
        "page_size": 1,
    }
    res = requests.get(url, params=params)
    data = res.json()
    return {"product_name": data["products"][0].get('product_name',
                                                    data['products'][0].get('categories_old', "not specified")),
            "nutriments": data["products"][0]['nutriments'], "details": data["products"][0]}


def get_nutrition_barcode(barcode: str):
    url = f"https://world.openfoodfacts.net/api/v2/product/{barcode}"
    params = {
        "fields": "product_name,nutriments"
    }
    res = requests.get(url, params=params)
    data = res.json()
    return {"product_name": data["product"]['product_name'], "nutriments": data["product"]['nutriments']}
