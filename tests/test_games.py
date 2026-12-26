import pytest

from src.games import load_games


def write_config(tmp_path, text):
    path = tmp_path / "games.yaml"
    path.write_text(text)
    return path


def test_valid_games_are_loaded_with_default_name(tmp_path):
    path = write_config(tmp_path, "games:\n  - app_id: 10\n    name: ' Alpha '\n  - app_id: 20\n"
    )
    result = load_games(path)
    assert result == [
        {"app_id": 10, "name": "Alpha"},
        {"app_id": 20, "name": "app_20"},
    ]

def test_duplicate_app_ids_are_rejected(tmp_path):
    path = write_config(
        tmp_path,
        "games:\n  - app_id: 10\n    name: Alpha\n  - app_id: 10\n    name: Beta\n",
    )
    with pytest.raises(ValueError, match="Duplicate app_id"):
        load_games(path)
    
def test_text_app_id_is_rejected(tmp_path):
    path = write_config(tmp_path, 'games:\n  - app_id: "10"\n    name: Alpha\n'
    )
    with pytest.raises(ValueError, match="Invalid app_id"):
        load_games(path)