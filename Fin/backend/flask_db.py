# Helper for Flask DB session management
from contextlib import contextmanager
from backend.database import SessionLocal

@contextmanager
def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
