import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.db.base import Base
from app.main import app
from app.sports.config import SPORTS

NBA = SPORTS["nba"]


@pytest.fixture
def session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as session:
        yield session


@pytest.fixture
def client(session):
    app.dependency_overrides[get_db] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def add_team(session, config, team_id, abbreviation):
    session.add(config["team_model"](id=team_id, name=f"Team {abbreviation}", abbreviation=abbreviation))


def add_game(session, config, game_id, day, home_id, away_id, home_score, away_score, postseason=False, season=2025):
    session.add(
        config["game_model"](
            id=game_id,
            season=season,
            date=datetime.date(season, 11, day),
            postseason=postseason,
            home_team_id=home_id,
            away_team_id=away_id,
            home_score=home_score,
            away_score=away_score,
        )
    )


def add_rating(session, config, game_id, home_post, away_post):
    session.add(
        config["rating_model"](
            game_id=game_id,
            home_pre_catelo=1000.0,
            away_pre_catelo=1000.0,
            home_post_catelo=home_post,
            away_post_catelo=away_post,
        )
    )
