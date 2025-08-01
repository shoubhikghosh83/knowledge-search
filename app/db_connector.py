from typing import List

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from app.config import Config
from app.model.ppt_file import PPTFile
from app.model.ppt_slides import PptSlides


class DBConnector:
    def __init__(self):

        db_name = Config.DB_NAME
        user = Config.DB_USER
        password = Config.DB_PASSWORD
        host = Config.DB_HOST
        port = Config.DB_PORT
        self.db_url = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
        self.engine = create_engine(self.db_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    @contextmanager
    def get_session(self) -> Session:
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def insert_ppt_file(self, ppt_file: PPTFile):
        with self.get_session() as session:
            session.add(ppt_file)
            session.commit()

    def insert_ppt_slides(self, ppt_slides: list):
        with self.get_session() as session:
            session.add_all(ppt_slides)
            session.commit()

    def get_slides_by_ppt_id(self, ppt_id: str):
        """
        Fetches all slides from the ppt_slides table for a given ppt_id.
        Returns a list of PptSlides objects.
        """

        with self.get_session() as session:
            slides = session.query(PptSlides).filter(PptSlides.ppt_id == ppt_id).all()
            # Eagerly load all attributes before detaching
            for slide in slides:
                _ = slide.id
                _ = slide.ppt_id
                _ = slide.slide_id
                _ = slide.slide_path
                _ = slide.image_path
                _ = slide.slide_title
                _ = slide.slide_metadata
                _ = slide.slide_summary
                session.expunge(slide)
            return slides

    def fetch_slide_metadata_from_db(self, slide_ids: List[str]) -> List[dict]:
        with self.get_session() as session:
            slides = session.query(PPTFile).filter(PPTFile.ppt_id.in_(slide_ids)).all()
            slide_metadata = []
            for slide in slides:
                metadata = {
                    "title": slide.slide_title,
                    "ppt_name": slide.ppt_id,
                    "image_path": slide.image_path,
                    "slide_summary": slide.slide_summary or ""
                }
                slide_metadata.append(metadata)
            return slide_metadata



