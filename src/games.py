from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "games.yaml"


def load_games(path: Path = CONFIG_PATH) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    games = config["games"]
    if not games:
        raise ValueError("Games config has no games")

    cleaned = []
    seen = set()
    for game in games:
        app_id = game["app_id"]
        if not isinstance(app_id, int) or isinstance(app_id, bool) or app_id <= 0:
            raise ValueError(f"Invalid app_id: {app_id!r}")
        if app_id in seen:
            raise ValueError(f"Duplicate app_id: {app_id}")
        seen.add(app_id)
        name = str(game.get("name") or f"app_{app_id}").strip()
        cleaned.append({"app_id": app_id, "name": name})
    return cleaned