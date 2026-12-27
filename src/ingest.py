import logging
import sys
from datetime import datetime, timezone

from psycopg.types.json import Jsonb

from src.db import get_connection
from src.games import load_games
from src.slots import current_slot
from src.steam_client import get_player_count

log = logging.getLogger(__name__)

INSERT_SNAPSHOT = """
    INSERT INTO bronze.player_snapshots
        (app_id, snapshot_slot, fetched_at, player_count, api_result, raw_response)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (app_id, snapshot_slot) DO NOTHING
"""


def ingest_player_snapshots(conn, games, slot):
    inserted = skipped = failed = 0
    for game in games:
        app_id = game["app_id"]
        try:
            payload = get_player_count(app_id)
            fetched_at = datetime.now(timezone.utc)
        except Exception:
            log.exception("Failed to fetch player count for app_id=%s", app_id)
            failed += 1
            continue

        with conn.cursor() as cur:
            cur.execute(
                INSERT_SNAPSHOT,
                (
                    app_id,
                    slot,
                    fetched_at,
                    payload.get("player_count"),
                    payload.get("result"),
                    Jsonb(payload),
                ),
            )
            if cur.rowcount == 1:
                inserted += 1
            else:
                skipped += 1
        conn.commit()
    return inserted, skipped, failed


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    games = load_games()
    slot = current_slot()
    log.info("Slot %s, %d games", slot.isoformat(), len(games))
    with get_connection() as conn:
        inserted, skipped, failed = ingest_player_snapshots(conn, games, slot)
    log.info("Done: inserted=%d skipped=%d failed=%d", inserted, skipped, failed)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()