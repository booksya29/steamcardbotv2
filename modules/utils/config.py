import dotenv, os, json
from modules.base_dir import BASE_DIR
dotenv.find_dotenv(
    filename = str(BASE_DIR / '.env')
)
dotenv.load_dotenv()
tg_token = os.getenv('tg_token') 
password = os.getenv('password')
steam_api = os.getenv('steam_key_booksya29')


def get_steam_id(login):
    with open(str(BASE_DIR / 'data' / 'chrome' / 'account.json')) as f:
        data = json.load(f)
        data : list
        account : dict
        for account in data:
            if login in account.values():
                return account.get('id')
                
def get_steam_logins() -> list:
    logins = []
    with open(str(BASE_DIR / 'data' / 'chrome' / 'account.json')) as f:
        data = json.load(f)
        for i in data:
            logins.append(i.get('login'))
        return logins