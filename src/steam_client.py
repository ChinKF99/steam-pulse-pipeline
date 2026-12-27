import logging
import time

import requests

PLAYERS_URL = "https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/"
NEWS_URL = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"

RETRYABLE_STATUS = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 4

log = logging.getLogger(__name__)


def _get_json(url, params):
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.get(url, params=params, timeout=30)
        except (requests.Timeout, requests.ConnectionError) as err:
            reason = type(err).__name__
        else:
            if response.status_code not in RETRYABLE_STATUS:
                response.raise_for_status()
                return response.json()
            reason = f"HTTP {response.status_code}"

        if attempt == MAX_ATTEMPTS:
            raise RuntimeError(f"Giving up after {MAX_ATTEMPTS} attempts: {reason}")
        wait = 2 ** (attempt - 1)
        log.warning("Attempt %d failed (%s). Retrying in %d seconds.", attempt, reason, wait)
        time.sleep(wait)


def get_player_count(app_id):
    return _get_json(PLAYERS_URL, {"appid": app_id})["response"]


def get_news(app_id, count=5):
    return _get_json(NEWS_URL, {"appid": app_id, "count": count})