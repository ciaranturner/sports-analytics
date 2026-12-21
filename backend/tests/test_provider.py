import datetime

from conftest import NBA, add_game, add_rating, add_team

from app.provider.backfill import _is_excluded, _mark_games_past_regular_season
from app.provider.games import MLBApiGame, NBAApiGame, NFLApiGame
from app.sports.process_games import _seasons_with_unrated_games


def _nba_game(**overrides):
    data = {
        "id": 1,
        "date": "2025-11-01",
        "season": 2025,
        "status": "Final",
        "postseason": False,
        "home_team": {"id": 2, "full_name": "Boston Celtics", "abbreviation": "BOS"},
        "visitor_team": {"id": 20, "full_name": "New York Knicks", "abbreviation": "NYK"},
        "home_team_score": 110,
        "visitor_team_score": 100,
        "ist_stage": None,
    }
    return NBAApiGame.model_validate(data | overrides)


def _nfl_game(**overrides):
    data = {
        "id": 1,
        "date": "2026-01-04T01:00:00.000Z",
        "season": 2025,
        "status": "Final",
        "postseason": False,
        "home_team": {"id": 16, "full_name": "Kansas City Chiefs", "abbreviation": "KC"},
        "visitor_team": {"id": 4, "full_name": "Buffalo Bills", "abbreviation": "BUF"},
        "home_team_score": 27,
        "visitor_team_score": 24,
    }
    return NFLApiGame.model_validate(data | overrides)


def _mlb_game(**overrides):
    data = {
        "id": 1,
        "date": "2026-07-04T02:10:00.000Z",
        "season": 2026,
        "status": "STATUS_FINAL",
        "postseason": False,
        "season_type": "regular",
        "home_team": {"id": 19, "display_name": "Los Angeles Dodgers", "abbreviation": "LAD"},
        "away_team": {"id": 26, "display_name": "San Francisco Giants", "abbreviation": "SF"},
        "home_team_data": {"runs": 5},
        "away_team_data": {"runs": 3},
    }
    return MLBApiGame.model_validate(data | overrides)


def test_nba_date_is_kept_as_is():
    assert _nba_game().game_date() == datetime.date(2025, 11, 1)


def test_nfl_night_game_keeps_its_pacific_date():
    assert _nfl_game().game_date() == datetime.date(2026, 1, 3)


def test_nfl_afternoon_game_keeps_its_date():
    assert _nfl_game(date="2026-01-04T18:00:00.000Z").game_date() == datetime.date(2026, 1, 4)


def test_mlb_night_game_keeps_its_pacific_date():
    assert _mlb_game().game_date() == datetime.date(2026, 7, 3)


def test_final_status_per_sport():
    assert _nba_game().is_final()
    assert not _nba_game(status="4th Qtr").is_final()
    assert _nfl_game().is_final()
    assert _nfl_game(status="Final/OT").is_final()
    assert _mlb_game().is_final()
    assert not _mlb_game(status="STATUS_POSTPONED").is_final()


def test_nfl_game_without_scores_parses():
    game = _nfl_game(status="Scheduled", home_team_score=None, visitor_team_score=None)

    assert not game.is_final()


def test_nba_cup_final_is_excluded():
    assert _nba_game(ist_stage="Championship").is_excluded()
    assert not _nba_game(ist_stage="Semifinals").is_excluded()


def test_mlb_spring_training_is_excluded():
    assert _mlb_game(season_type="spring_training").is_excluded()
    assert not _mlb_game().is_excluded()


def test_nba_extract():
    assert _nba_game().extract() == {
        "home_team": {"id": 2, "name": "Boston Celtics", "abbreviation": "BOS"},
        "away_team": {"id": 20, "name": "New York Knicks", "abbreviation": "NYK"},
        "game": {"home_team_id": 2, "away_team_id": 20, "home_score": 110, "away_score": 100},
    }


def test_nfl_extract():
    assert _nfl_game().extract() == {
        "home_team": {"id": 16, "name": "Kansas City Chiefs", "abbreviation": "KC"},
        "away_team": {"id": 4, "name": "Buffalo Bills", "abbreviation": "BUF"},
        "game": {"home_team_id": 16, "away_team_id": 4, "home_score": 27, "away_score": 24},
    }


def test_mlb_extract():
    assert _mlb_game().extract() == {
        "home_team": {"id": 19, "name": "Los Angeles Dodgers", "abbreviation": "LAD"},
        "away_team": {"id": 26, "name": "San Francisco Giants", "abbreviation": "SF"},
        "game": {"home_team_id": 19, "away_team_id": 26, "home_score": 5, "away_score": 3},
    }


def test_games_with_placeholder_teams_are_excluded():
    game = _nba_game(visitor_team={"id": -1, "full_name": "TBD", "abbreviation": "TBD"})

    assert _is_excluded(game, game.extract())
    assert not _is_excluded(_nba_game(), _nba_game().extract())


def test_games_past_the_home_teams_regular_season_are_postseason(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_team(session, NBA, 3, "MIA")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 1, 3, 110, 100)
    add_game(session, NBA, 12, 3, 3, 1, 110, 100)
    add_game(session, NBA, 13, 4, 1, 2, 110, 100)

    _mark_games_past_regular_season(session, NBA["game_model"], 2, 2025)
    postseason = {game.id: game.postseason for game in session.query(NBA["game_model"]).all()}

    assert postseason == {10: False, 11: False, 12: False, 13: True}


def test_seasons_with_unrated_games(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100, season=2023)
    add_rating(session, NBA, 10, 1010.0, 990.0)
    add_game(session, NBA, 11, 1, 1, 2, 110, 100, season=2024)
    add_game(session, NBA, 12, 1, 1, 2, 110, 100, season=2025, postseason=True)

    assert _seasons_with_unrated_games(session, NBA["game_model"], NBA["rating_model"]) == [2024]
