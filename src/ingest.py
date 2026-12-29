import logging
import sys
from datetime import datetime, timezone

from psycopg.types.json import Jsonb

from src.db import get_connection
from src.games import load_games
from src.slots import current_slot
from src.steam_client import get_news, get_player_count
import argparse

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


INSERT_NEWS = """
    INSERT INTO bronze.news_posts
        (app_id, gid, post_date_raw, title, url, raw_item, fetched_at)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (app_id, gid) DO NOTHING
"""


def ingest_news(conn, games, count=20):
    inserted = skipped = failed = 0
    for game in games:
        app_id = game["app_id"]
        try:
            payload = get_news(app_id, count=count)
            fetched_at = datetime.now(timezone.utc)
            items = payload["appnews"].get("newsitems", [])
        except Exception:
            log.exception("Failed to fetch news for app_id=%s", app_id)
            failed += 1
            continue

        with conn.cursor() as cur:
            for item in items:
                cur.execute(
                    INSERT_NEWS,
                    (
                        app_id,
                        str(item["gid"]),
                        item.get("date"),
                        item.get("title"),
                        item.get("url"),
                        Jsonb(item),
                        fetched_at,
                    ),
                )
                if cur.rowcount == 1:
                    inserted += 1
                else:
                    skipped += 1
        conn.commit()
    return inserted, skipped, failed


def main(job):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    games = load_games()
    with get_connection() as conn:
        if job == "players":
            slot = current_slot()
            log.info("Players job: slot %s, %d games", slot.isoformat(), len(games))
            inserted, skipped, failed = ingest_player_snapshots(conn, games, slot)
        else:
            log.info("News job: %d games", len(games))
            inserted, skipped, failed = ingest_news(conn, games)
    log.info("Done (%s): inserted=%d skipped=%d failed=%d", job, inserted, skipped, failed)
    if failed:
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one ingestion job.")
    parser.add_argument("job", choices=["players", "news"])
    main(parser.parse_args().job)