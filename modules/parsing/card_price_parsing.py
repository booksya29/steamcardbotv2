from modules.utils.config import steam_api
import requests


async def card_parsing():
    url = "https://api.steampowered.com/ISteamUserStats/GetSchemaForGame/v2/"
    params = {
        'key': steam_api,
        'appid': 582660,
        'l': 'ukrainian'
        }
    conn = requests.get(url=url, params=params)
    print(conn.text)
    print(conn.url)