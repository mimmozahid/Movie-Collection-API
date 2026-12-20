from fastapi import FastAPI, Depends, HTTPException, Query
from database import engine, Session_local as SessionLocal
import model
from typing import Annotated, Optional, Literal
from sqlalchemy.orm import Session
from model import Movies
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse

app = FastAPI()
model.Base.metadata.create_all(bind= engine)


class Create_Movie (BaseModel):
    movie_id:Annotated [int , Field (...)]
    title:Annotated [str , Field (..., max_length=350)]
    director:Annotated [str , Field (...)]
    genre: Annotated[Literal["action", "comedy", "drama", "thriller"], Field(...)]
    duration:Annotated [int , Field (...)]
    rating:Annotated [float , Field (...)]

class Update_Movie (BaseModel):
    title:Annotated [Optional[str] , Field (default=None, max_length=350)]
    director:Annotated [Optional[str] , Field (default=None)]
    genre: Annotated[Optional[Literal["action", "comedy", "drama", "thriller"]], Field(default=None)]
    duration:Annotated [Optional[int] , Field (default=None)]
    rating:Annotated [Optional[float] , Field (default=None)]

def get_db ():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@app.get("/movies")
def view_all_movies(db:db_dependency):
    return db.query(Movies).all()

@app.get ("/movies/sort")
def view_sorted_movies(db: db_dependency, sorted_by: str = Query(..., description="Sort by movie_id, title, director, genre, duration, or rating"), order: str = Query("asc", description="Choose order: asc or desc")):
    valid_field = ["movie_id", "title", "director", "genre", "duration", "rating"]

    if sorted_by not in valid_field:
        raise HTTPException(status_code=404, detail=f"Invalid field. select from {valid_field}")

    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=404, detail="choose asc or desc")

    sort_column = getattr(Movies, sorted_by)
    if order == "desc":
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()

    return db.query(Movies).order_by(sort_column).all()

@app.get("/movies/{movie_id}")
def view_all_movies(db:db_dependency, movie_id:int):
    specific_movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()

    if specific_movie is not None:
        return specific_movie
    else:
        raise HTTPException(status_code=404, detail="Movie not found")


@app.post("/create")
def create_todos(db:db_dependency, new_movie:Create_Movie):
    existing_movie = db.query(Movies).filter(Movies.movie_id == new_movie.movie_id).first()
    if existing_movie is not None:
        raise HTTPException(status_code=400, detail="This movie already exists")

    movie_model = Movies(**new_movie.model_dump())
    db.add(movie_model)
    db.commit()

    return JSONResponse(status_code=201,content={"message":"Movie Created Successfully"})

@app.put("/update/{movie_id}")
def update_todos(db: db_dependency, update_movie: Update_Movie, movie_id: int):
    todo = db.query(Movies).filter(Movies.movie_id == movie_id).first()

    if todo is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    update_data = update_movie.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr (todo, key, value)

    db.commit()

    return JSONResponse(status_code=200,content={"message":"Movie Updated Successfully"})


@app.delete("/delete/{movie_id}")
def delete_movie(db: db_dependency, movie_id: int):
    movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()

    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    db.query(Movies).filter(Movies.movie_id == movie_id).delete()

    db.commit()

    return JSONResponse(status_code=200,content={"message":"Movie deleted Successfully"})