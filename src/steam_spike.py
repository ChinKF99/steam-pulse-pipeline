import requests

PLAYERS_URL = "https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/"
NEWS_URL = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"


def get_player_count(appid):
    response = requests.get(PLAYERS_URL, params={"appid": appid}, timeout=30)
    response.raise_for_status()
    return response.json()["response"]


def get_news(appid, count=5):
    response = requests.get(
        NEWS_URL, params={"appid": appid, "count": count}, timeout=30
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    appids = (1867240, 3513350, 4508340, 3564740, 2694490)
    for appid in appids:
        print(appid, get_player_count(appid))

    news = get_news(appids[0])
    appnews = news["appnews"]
    print("appnews keys:", list(appnews.keys()))
    items = appnews.get("newsitems", [])
    print("number of items:", len(items))
    if items:
        print("item fields:", sorted(items[0].keys()))
        for item in items:
            print("-", item.get("title"))