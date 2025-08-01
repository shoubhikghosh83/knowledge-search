from sqlalchemy import Column, Integer, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class PptSlides(Base):
    __tablename__ = 'ppt_slides'

    id = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    ppt_id = Column(Text, nullable=False)
    slide_id = Column(Text)
    slide_path = Column(Text)
    image_path = Column(Text)
    slide_title = Column(Text)
    slide_metadata = Column(Text)
    slide_summary = Column(Text)
