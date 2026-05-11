import json, os
from modules.base_dir import BASE_DIR
from modules.utils.logger import logger


def uncheck_ids_read() -> dict:
    f_path = BASE_DIR / "data" / "game_ids" / "app_ids_list.json"
    with open(f_path, "rt") as f:
        return json.load(f)


def uncheck_ids_write(ids: dict):
    f_path = BASE_DIR / "data" / "game_ids" / "app_ids_list.json"
    with open(f_path, "wt") as f:
        json.dump(ids, f)
    logger.debug("Записав всі спаршені айді.")


def true_game_clear():
    f_path = BASE_DIR / "data" / "game_ids" / "true_games.json"
    with open(f_path, "wt") as f:
        json.dump([], f)


def true_game_read():
    f_path = BASE_DIR / "data" / "game_ids" / "true_games.json"
    with open(f_path, "rt", encoding="utf-8") as f:
        return json.load(f)


def true_game_write(id: int):
    json_read = true_game_read()
    json_read.append(id)
    f_path = BASE_DIR / "data" / "game_ids" / "true_games.json"
    with open(f_path, "wt", encoding="utf-8") as f:
        json.dump(list(set(json_read)), f)
        logger.debug("Успішно записав всі вигідні айдішнікі.")


def login_games_read(login: str) -> list:
    f_path = BASE_DIR / "data" / "game_ids" / f"{login}.json"
    if os.path.exists(f_path):
        with open(f_path, "rt") as f:
            return json.load(f)
    else:
        logger.warning(f"Не існує файлу {login}.json. Створюю..")
        with open(f_path, "wt") as f:
            json.dump([], f)
    return []


def login_games_write(login: str, ids: list):
    path_f = BASE_DIR / "data" / "game_ids" / f"{login}.json"
    with open(path_f, "wt") as f:
        json.dump(ids, f)
    logger.debug(f"Успішно записав всі айді для аккаунта {login}")


async def account_info() -> dict:
    f_path = BASE_DIR / "data" / "chrome" / "account.json"
    with open(f_path, "rt") as f:
        return json.load(f)
