from sqlalchemy import Column, Date, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class PPTFile(Base):
    __tablename__ = 'ppt_files'
    __table_args__ = {'schema': 'public'}

    created_at = Column(Date, nullable=False)
    ppt_name = Column(Text, nullable=False)
    ppt_id = Column(Text, primary_key=True, nullable=False)
