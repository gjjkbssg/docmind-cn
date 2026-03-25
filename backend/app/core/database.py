from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

engine = create_engine(f"sqlite:///{settings.sqlite_path}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_document_columns() -> None:
    inspector = inspect(engine)
    if 'documents' not in inspector.get_table_names():
        return
    columns = {column['name'] for column in inspector.get_columns('documents')}
    with engine.begin() as connection:
        if 'progress' not in columns:
            connection.execute(text("ALTER TABLE documents ADD COLUMN progress INTEGER NOT NULL DEFAULT 0"))
        if 'current_step' not in columns:
            connection.execute(text("ALTER TABLE documents ADD COLUMN current_step VARCHAR NOT NULL DEFAULT 'uploading'"))
