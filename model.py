from database import Base
from sqlalchemy import Column, Float, Integer, String

class Movies (Base):

    __tablename__ = 'movies'

    movie_id = Column (Integer, primary_key=True)
    title = Column (String)
    director = Column (String)
    genre = Column (String)
    duration = Column (Integer, default=0)
    rating = Column (Float)

