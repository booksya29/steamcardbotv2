import json, re
from bs4 import BeautifulSoup


def unparsing_history_json(data: dict) -> dict:
    """
    Розпаршує історію маркету Steam для бази даних.

    Args:
        data (dict): JSON дані з історії маркету.

    Returns:
        dict: {
            "transaction_id": {
                "game_id": int,
                "price": float
            }
        }
    """
    if not isinstance(data, dict):
        logger.error("Повернув список замість словника.. ")
        return False
    hovers_text = data.get("hovers", "")
    pattern = r"(?:history_row_|mylisting_)(\d+(?:_\d+)?).*?753,\s*['\"]?6['\"]?,\s*['\"](\d+)['\"]"
    transaction_to_asset = {
        t_id: a_id for t_id, a_id in re.findall(pattern, hovers_text)
    }

    assets_root = data.get("assets", {}).get("753", {}).get("6", {})
    soup = BeautifulSoup(data.get("results_html", ""), "lxml")

    db_ready_data = {}

    for row in soup.select(".market_listing_row"):
        full_id = row.get("id", "")
        if not full_id:
            continue

        short_id = full_id.replace("history_row_", "").replace("mylisting_", "")
        asset_id = transaction_to_asset.get(short_id)

        price_el = row.select_one(".market_listing_price")
        if price_el and asset_id in assets_root:

            price_text = price_el.get_text(strip=True).replace(",", ".")
            price_match = re.search(r"(\d+\.?\d*)", price_text)
            price = float(price_match.group(1)) if price_match else 0.0

            db_ready_data[short_id] = {
                "game_id": int(assets_root[asset_id].get("market_fee_app")),
                "price": price,
            }

    return db_ready_data
