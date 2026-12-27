CREATE SCHEMA IF NOT EXISTS bronze;

CREATE TABLE IF NOT EXISTS bronze.player_snapshots (
    app_id         integer      NOT NULL,
    snapshot_slot  timestamptz  NOT NULL,
    fetched_at     timestamptz  NOT NULL,
    player_count   integer,
    api_result     integer,
    raw_response   jsonb        NOT NULL,
    ingested_at    timestamptz  NOT NULL DEFAULT now(),
    PRIMARY KEY (app_id, snapshot_slot)
);

CREATE TABLE IF NOT EXISTS bronze.news_posts (
    app_id         integer      NOT NULL,
    gid            text         NOT NULL,
    post_date_raw  bigint,
    title          text,
    url            text,
    raw_item       jsonb        NOT NULL,
    fetched_at     timestamptz  NOT NULL,
    ingested_at    timestamptz  NOT NULL DEFAULT now(),
    PRIMARY KEY (app_id, gid)
);