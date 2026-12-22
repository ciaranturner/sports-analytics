from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_SSL_CA, DB_USER

POOL_RECYCLE_SECONDS = 300


def ssl_connect_args(ssl_ca: str | None) -> dict[str, str | bool]:
    if not ssl_ca:
        return {}
    return {"ssl_ca": ssl_ca, "ssl_verify_cert": True, "ssl_verify_identity": True}


engine = create_engine(
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
    connect_args=ssl_connect_args(DB_SSL_CA),
    pool_recycle=POOL_RECYCLE_SECONDS,
)
SessionLocal = sessionmaker(bind=engine)
