from collections.abc import Generator

from sqlalchemy.orm import Session

from rag_service.database.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
