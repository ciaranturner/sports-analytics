from types import SimpleNamespace

import pytest
from conftest import NBA, add_game, add_team

from app.sports.config import SPORTS
from app.sports.process_games import INITIAL_CATELO, _process_season


def _ratings(session):
    rating_model = NBA["rating_model"]
    return {rating.game_id: rating for rating in session.query(rating_model).all()}


def _three_game_season(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_team(session, NBA, 3, "MIA")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_game(session, NBA, 11, 2, 2, 3, 99, 101)
    add_game(session, NBA, 12, 3, 1, 3, 120, 90)
    add_game(session, NBA, 13, 4, 1, 2, 100, 90, postseason=True)


def test_first_game_starts_both_teams_at_initial_catelo(session):
    _three_game_season(session)

    _process_season(session, NBA, 2025)
    rating = _ratings(session)[10]

    assert rating.home_pre_catelo == INITIAL_CATELO
    assert rating.away_pre_catelo == INITIAL_CATELO


def test_ratings_carry_forward_between_games(session):
    _three_game_season(session)

    _process_season(session, NBA, 2025)
    ratings = _ratings(session)

    assert ratings[11].home_pre_catelo == ratings[10].away_post_catelo
    assert ratings[12].home_pre_catelo == ratings[10].home_post_catelo
    assert ratings[12].away_pre_catelo == ratings[11].away_post_catelo


def test_postseason_games_are_not_rated(session):
    _three_game_season(session)

    count = _process_season(session, NBA, 2025)

    assert count == 3
    assert 13 not in _ratings(session)


def test_rerunning_a_season_replaces_its_ratings(session):
    _three_game_season(session)

    _process_season(session, NBA, 2025)
    _process_season(session, NBA, 2025)

    assert len(_ratings(session)) == 3


def test_seasons_start_fresh(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100, season=2024)
    add_game(session, NBA, 11, 1, 1, 2, 110, 100, season=2025)

    _process_season(session, NBA, 2024)
    _process_season(session, NBA, 2025)

    assert _ratings(session)[11].home_pre_catelo == INITIAL_CATELO


def _rate(sport, home_score, away_score, home_rating=1000.0, away_rating=1000.0):
    game = SimpleNamespace(home_score=home_score, away_score=away_score)
    team = SimpleNamespace(home_adv=100.0)
    return SPORTS[sport]["process_game"](game, team, team, home_rating, away_rating)


@pytest.mark.parametrize("sport", SPORTS.keys())
def test_winner_gains_and_loser_drops(sport):
    result = _rate(sport, 3, 1)

    assert result["home_post_catelo"] > 1000.0
    assert result["away_post_catelo"] < 1000.0


@pytest.mark.parametrize("sport", SPORTS.keys())
def test_rating_change_is_zero_sum(sport):
    result = _rate(sport, 1, 4, home_rating=1050.0, away_rating=980.0)

    assert result["home_post_catelo"] + result["away_post_catelo"] == pytest.approx(1050.0 + 980.0)


@pytest.mark.parametrize("sport", SPORTS.keys())
def test_bigger_margin_moves_ratings_more(sport):
    close = _rate(sport, 2, 1)
    blowout = _rate(sport, 9, 1)

    assert blowout["home_post_catelo"] > close["home_post_catelo"]


@pytest.mark.parametrize("sport", SPORTS.keys())
def test_upset_moves_ratings_more_than_expected_win(sport):
    favourite_wins = _rate(sport, 2, 1, home_rating=1100.0, away_rating=900.0)
    underdog_wins = _rate(sport, 1, 2, home_rating=1100.0, away_rating=900.0)

    assert 1100.0 - underdog_wins["home_post_catelo"] > favourite_wins["home_post_catelo"] - 1100.0
