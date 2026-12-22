from conftest import NBA, add_game, add_rating, add_team


def _season(session):
    add_team(session, NBA, 1, "BOS")
    add_team(session, NBA, 2, "NYK")
    add_game(session, NBA, 10, 1, 1, 2, 110, 100)
    add_rating(session, NBA, 10, 1010.0, 990.0)
    session.commit()


def test_seasons(client, session):
    _season(session)

    response = client.get("/nba/seasons")

    assert response.status_code == 200
    assert response.json() == [2025]


def test_standings(client, session):
    _season(session)

    response = client.get("/nba/seasons/2025/teams")
    rows = {row["abbreviation"]: row for row in response.json()}

    assert response.status_code == 200
    assert rows["BOS"]["wins"] == 1
    assert rows["BOS"]["catelo"] == 1010.0


def test_team_detail(client, session):
    _season(session)

    response = client.get("/nba/seasons/2025/teams/BOS")
    body = response.json()

    assert response.status_code == 200
    assert body["team"]["abbreviation"] == "BOS"
    assert body["team"]["current_catelo"] == 1010.0
    assert body["history"] == [
        {
            "date": "2025-11-01",
            "catelo": 1010.0,
            "opponent": "NYK",
            "home": True,
            "team_score": 110,
            "opponent_score": 100,
        }
    ]


def test_team_detail_without_games_has_no_catelo(client, session):
    _season(session)

    response = client.get("/nba/seasons/2024/teams/BOS")

    assert response.status_code == 200
    assert response.json()["team"]["current_catelo"] is None
    assert response.json()["history"] == []


def test_unknown_team_is_404(client, session):
    _season(session)

    response = client.get("/nba/seasons/2025/teams/XYZ")

    assert response.status_code == 404


def test_unknown_sport_is_422(client):
    response = client.get("/nhl/seasons")

    assert response.status_code == 422


def test_responses_are_cached_by_the_cdn(client, session):
    _season(session)

    for path in ("/nba/seasons", "/nba/seasons/2025/teams", "/nba/seasons/2025/teams/BOS"):
        assert "s-maxage=3600" in client.get(path).headers["cache-control"]


def test_errors_are_not_cached(client, session):
    _season(session)

    assert "cache-control" not in client.get("/nba/seasons/2025/teams/XYZ").headers
    assert "cache-control" not in client.get("/nhl/seasons").headers
