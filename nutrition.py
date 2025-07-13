import requests

def get_nutriments(name):
    url = "https://world.openfoodfacts.org/cgi/search.pl"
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