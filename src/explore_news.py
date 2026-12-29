from collections import Counter
from datetime import datetime, timezone

from src.games import load_games
from src.steam_client import get_news


def main():
    all_items = []
    for game in load_games():
        items = get_news(game["app_id"], count=20)["appnews"].get("newsitems", [])
        print(game["app_id"], "items:", len(items))
        all_items.extend(items)

    gids = [item["gid"] for item in all_items]
    pairs = [(item["appid"], item["gid"]) for item in all_items]
    print("total items:", len(all_items))
    print("unique gids:", len(set(gids)))
    print("unique (appid, gid) pairs:", len(set(pairs)))
    print("gid types:", Counter(type(g).__name__ for g in gids))
    print("date types:", Counter(type(item["date"]).__name__ for item in all_items))
    print("top feednames:", Counter(item.get("feedname") for item in all_items).most_common(5))

    sample = all_items[0]["date"]
    print("sample date:", sample, "->", datetime.fromtimestamp(sample, tz=timezone.utc))


if __name__ == "__main__":
    main()