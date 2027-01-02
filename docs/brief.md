# Steam Pulse Pipeline: Brief (lite) v1

Author: Chin | Version: 1 | Date: 2026-12-26
Status: DRAFT written with Claude. Items under "Decisions to confirm" are defaults. Chin must be able to explain each one before locking.

## Purpose
Collect Steam concurrent player counts for a config-driven list of games on a schedule, collect their news posts, flag patch posts with a documented rule, and measure whether player counts change after patches. Built as a portfolio data engineering project: scheduled ingestion, safe reruns, data quality checks, tests, and a dashboard.

## Business questions (each answerable with a number)
1. For each tracked game, how did the average daily peak players in the 7 days after a patch post compare with the 7 days before (absolute change and % change)?
2. How many patch posts did each game publish per month, and what share of its news posts are patch posts?
3. At what UTC hour does each game usually reach its daily peak?
4. Data health: what % of expected snapshots was collected each day, and which days failed a quality check?

## Definitions (formulas the code can apply)
- **Snapshot:** one call to GetNumberOfCurrentPlayers for one app. We store our own `fetched_at` in UTC, because the response contains no timestamp (observed in testing; confirm in docs).
- **Snapshot interval:** every 15 minutes, so 96 expected snapshots per game per day. Call volume = 96 x number of games. With 20 games that is 1,920 calls a day, under 2% of the 100,000 daily limit.
- **Daily peak:** the highest `player_count` among a game's snapshots on a UTC calendar day.
- **Coverage:** `snapshots_collected / 96` for a game on a UTC day. A day with coverage below 90% (fewer than 87 snapshots) is a **bad day**. Bad days are excluded from patch-effect windows.
- **Coverage note:** the strict rule depends on each studio's naming. Games like Path of Exile 2 and Warframe
  announce updates without the words patch/hotfix/version number, so they produce no strict patch events.
  Patch-effect analysis (question 1) covers games with at least one strict event.
  A broader "release-like" flag is planned, to be designed from hand-labelled data.
- **Missing snapshot:** an expected 15-minute slot with no stored row.
- **Patch post (v2.1 rule, precision-first):** an OFFICIAL news post (feedname = steam_community_announcements)
  whose title, case-insensitive, contains "patch" or "hotfix", or "version" followed by a number (e.g. Version 4.0),
  or a three-part number such as 0.3.3, AND does not contain "preview" or "recap".
  The word "update" alone is not used.
  - Known misses: release posts like "Season 03 is now live", "1.0 Full Release", client/launcher notices,
    maintenance notices, and official titles in other languages.
  - Posts from news sites (PlayGround.ru, GamingOnLinux, etc.) are never patch posts.
- **Patch event:** the earliest flagged post for a game, plus any flagged post from the same game within 48 hours
  after it. Patch effect is measured per event, not per post.
- **Patch effect:** for a patch post on UTC date D, `mean(daily peak, D+1 to D+7) - mean(daily peak, D-7 to D-1)`, also shown as a % of the before-mean. Exclude day D itself. Require at least 5 valid (non-bad) days in each window. If another patch post falls inside either window, flag the row as "overlapping" and report it separately.
- **News post identity:** the post's `gid` field (assumed unique and stable; to be verified on a larger sample).
- **Time rule:** all stored timestamps are UTC. The news `date` field is assumed to be a Unix timestamp (to be verified), converted to UTC.

## Scope
**In:** a config list of Steam games (start with 5, scale to about 20), player-count snapshots, news posts, patch flagging, daily peaks, patch-effect analysis, dashboard, README with architecture diagram.

**Out:** unofficial store or market endpoints, item prices, any Steam user data (profiles, friends, inventories), real-time streaming, other platforms, machine-learning classification, selling or redistributing the data.

## Sources and constraints
See `docs/terms_steam.md`. Key points: 100,000 calls a day, documented endpoints only, non-commercial use, credit line on public pages, and Valve can change or end the API without notice.

## Deliverables
- Scheduled pipeline with Bronze, Silver and Gold layers in PostgreSQL (Docker)
- Config-driven game list with a tested loader
- Quality checks that fail loudly, and tests
- Dashboard answering the four business questions, with a "data as of" timestamp
- README with architecture diagram and a known-limitations section

## Success criteria (checkable)
1. Runs unattended for 10 consecutive days with at least 95% of expected snapshots collected overall.
2. A forced rerun of an ingestion run creates zero duplicate snapshot rows and zero duplicate news rows.
3. Every news post is stored exactly once, keyed by `gid`.
4. Quality checks run on every load and stop the run on: null `app_id`, null `fetched_at`, negative or non-integer `player_count`, duplicate keys.
5. HTTP failures (429, 5xx, timeouts) trigger retries with waiting, and every failure is logged. None pass silently.
6. The patch-post rule is validated on at least 50 hand-labelled titles, and the result is reported.
7. The dashboard answers questions 1 to 4 and shows when data was last refreshed.
8. README contains an architecture diagram and states every limitation below.

## Known limitations (state these in the README)
- The API returns the current count only, so history starts the day collection starts.
- Collection runs on a laptop, so gaps happen when it is off. Coverage checks measure this.
- Counts may be cached by Valve's edge servers, so two close snapshots can be identical (observed once in testing; measure it).
- News posts are not structured as patch notes. Patch flagging is a heuristic, and many posts are not in English.
- Valve can change or end the API without notice, and the API terms date from 2010.
- Player counts start on the day collection starts, so only events with at least 7 days of data on both sides can be analysed.

## Risks and assumptions
- Assumption: the keyless endpoint keeps working. Mitigation: register an API key (see terms note).
- Risk: a game is delisted or renamed, so its count goes to zero or errors. Mitigation: quality check plus config flag.
- Risk: patch effect is confounded (sales, events, weekends). Mitigation: report it as an association, not a cause.

## Budget
USD 0. Local Docker, public API, no paid services.

## Decisions to confirm (Chin)
These defaults were chosen by Claude. Read each one and tell me if you disagree.
1. Snapshot interval of 15 minutes. Revisit after measuring how often counts repeat (cache effect).
2. UTC for all days and windows.
3. Patch rule excludes the word "update" (precision over recall).
4. 7-day windows before and after, excluding the patch day.
5. 90% coverage threshold for a "good" day.
6. Using the post's `gid` as its identity.

## Open questions
- Is `gid` unique and stable across many posts? (Check 100+ posts.)
- Is `date` a Unix timestamp? (Print one and convert it.)
- How long does Valve's cache last for player counts?
- Where do I get a list of games to track? (Start by hand-picking from the config file.)