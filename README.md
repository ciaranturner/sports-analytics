# Sports Analytics Platform

Custom Elo ("CatElo") ratings for NBA, NFL, and MLB. FastAPI + MySQL backend, React frontend. Work in progress.

## Done

- fastAPI backend with endpoints for seasons, standings and team rating history
- mySQL via SQLAlchemy, with per-sport models (NBA, NFL, MLB) built on shared base classes
- game ingest from balldontlie: full-season backfill and a daily update
- rating pipeline per sport, reset each season, with K, home advantage and margin tuned per sport
- react frontend with sortable standings, a season picker, and team pages with a rating chart and full game log
- backend organized as an `app` package, with env settings in `core/` and dependency-injected DB sessions
- alembic migrations for the schema
- pytest suite for stats, ratings, routes and the provider
- github actions for lint, format, tests and build
- seasons tagged on every game
- `pydantic-settings` for config and logging instead of prints
- daily cron script that runs from any path
- optional verified TLS for a hosted database (`DB_SSL_CA`)
- frontend cleanup: one API base URL, loading and error states, accessible links and sort buttons

## ToDo

- deploy: database on TiDB Cloud, API on Render, frontend on Cloudflare Pages
- move the daily update to github actions
- expected wins, plus best wins and worst losses per team
- backfill past seasons
- measure prediction accuracy (Brier score, log loss, calibration)
- preseason ratings instead of resetting every team to 1000
