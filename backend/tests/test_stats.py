from conftest import NBA, add_game, add_rating, add_team

from app.services.stats import catelo_history, seasons, standings, team_by_abbreviation
from app.sports.config import SPORTS

NFL = SPORTS["nfl"]


def _by_abbreviation(rows):
    return {row["abbreviation"]: row for row in rows}


def test_standings_counts_record_and_points(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 2, 1, 105, 95)
    add_game(session, NBA, 12, 3, 1, 2, 120, 90)

    table = _by_abbreviation(standings(session, NBA, 2025))

    assert table["BOS"]["wins"] == 2
    assert table["BOS"]["losses"] == 1
    assert table["BOS"]["points_for"] == 110 + 95 + 120
    assert table["BOS"]["points_against"] == 100 + 105 + 90
    assert table["NYK"]["wins"] == 1
    assert table["NYK"]["losses"] == 2


def test_standings_skips_postseason_in_record(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 2, 1, 120, 80, postseason=True)

    table = _by_abbreviation(standings(session, NBA, 2025))

    assert table["BOS"]["wins"] == 1
    assert table["BOS"]["losses"] == 0
    assert table["BOS"]["points_for"] == 110


def test_standings_counts_ties(session):
    add_team(session, NFL, 1, "KC")
    add_team(session, NFL, 2, "BUF")
    add_game(session, NFL, 10, 1, 1, 2, 20, 20)

    table = _by_abbreviation(standings(session, NFL, 2025))

    assert table["KC"]["ties"] == 1
    assert table["BUF"]["ties"] == 1
    assert table["KC"]["wins"] == 0


def test_standings_catelo_is_latest_rating(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 2, 1, 105, 95)
    add_rating(session, NBA, 10, 1010.0, 990.0)
    add_rating(session, NBA, 11, 1002.0, 998.0)

    table = _by_abbreviation(standings(session, NBA, 2025))

    assert table["BOS"]["catelo"] == 998.0
    assert table["NYK"]["catelo"] == 1002.0


def test_standings_catelo_is_none_without_ratings(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)

    table = _by_abbreviation(standings(session, NBA, 2025))

    assert table["BOS"]["catelo"] is None


def test_standings_only_includes_the_season(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100, season=2024)
    add_game(session, NBA, 11, 1, 1, 2, 110, 100, season=2025)

    table = _by_abbreviation(standings(session, NBA, 2025))

    assert table["BOS"]["wins"] == 1


def test_seasons_are_distinct_and_sorted(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100, season=2025)
    add_game(session, NBA, 11, 2, 1, 2, 110, 100, season=2024)
    add_game(session, NBA, 12, 3, 2, 1, 110, 100, season=2025)

    assert seasons(session, NBA) == [2024, 2025]


def test_catelo_history_is_from_the_teams_side(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 2, 1, 105, 95)
    add_rating(session, NBA, 10, 1010.0, 990.0)
    add_rating(session, NBA, 11, 1002.0, 998.0)

    history = catelo_history(session, NBA, 1, 2025)

    assert [entry["catelo"] for entry in history] == [1010.0, 998.0]
    assert [entry["home"] for entry in history] == [True, False]
    assert [(entry["team_score"], entry["opponent_score"]) for entry in history] == [(110, 100), (95, 105)]
    assert [entry["opponent"] for entry in history] == ["NYK", "NYK"]


def test_catelo_history_keeps_tied_scores(session):
    add_team(session, NFL, 1, "KC")
    add_team(session, NFL, 2, "BUF")
    add_game(session, NFL, 10, 1, 1, 2, 20, 20)
    add_rating(session, NFL, 10, 1000.0, 1000.0)

    history = catelo_history(session, NFL, 2, 2025)

    assert [(entry["team_score"], entry["opponent_score"]) for entry in history] == [(20, 20)]


def test_catelo_history_leaves_out_unrated_games(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 2, 1, 120, 80)
    add_rating(session, NBA, 10, 1010.0, 990.0)

    history = catelo_history(session, NBA, 1, 2025)

    assert len(history) == 1


def test_team_by_abbreviation(session):
    add_team(session, NBA, 1, "BOS")

    assert team_by_abbreviation(session, NBA, "BOS").id == 1
    assert team_by_abbreviation(session, NBA, "XYZ") is None
