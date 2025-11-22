from celery import Celery
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from datetime import date, timedelta
from .models import Book, Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./library.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

celery_app = Celery("library")
celery_app.conf.broker_url = "redis://localhost:6379/0"
celery_app.conf.result_backend = "redis://localhost:6379/0"


@celery_app.task
def archive_old_books():
    db = SessionLocal()
    try:
        threshold = date.today() - timedelta(days=365 * 10)

        old_books = (
            db.query(Book)
            .filter(Book.published_date < threshold, Book.is_archived == False)
            .all()
        )

        for book in old_books:
            book.is_archived = True

        db.commit()

        return f"Archived {len(old_books)} books published before {threshold}"
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
