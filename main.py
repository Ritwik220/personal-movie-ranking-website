import sqlalchemy.exc
from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, validators, FloatField
import requests
import os


api_key = os.environ['API_KEY']
access_token = os.environ['ACCESS_TOKEN']
app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
bootstrap = Bootstrap5(app)


url_base = "https://api.themoviedb.org/3/search/movie?query="


headers = {
    "accept": "application/json",
    "Authorization": "Bearer " + access_token
}


# Creating the movie rating form
class RateMovieForm(FlaskForm):
    rating = StringField('Rating', validators=[validators.input_required()])
    review = StringField('Review', validators=[validators.input_required()])
    done = SubmitField("Done")


class AddMoveForm(FlaskForm):
    movie_name = StringField('Movie Name', validators=[validators.input_required()])
    rating = FloatField('Rating', validators=[validators.input_required()])
    review = StringField('Review', validators=[validators.input_required()])
    add = SubmitField('Add Movie')


class Base(DeclarativeBase):
    pass


# CREATE DB
db = SQLAlchemy(model_class=Base)
db_path = os.path.abspath(os.path.join(os.path.dirname('top_movies.db'), "top_movies.db"))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


# CREATE TABLE
class Movie(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True)
    year: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(String(2500), unique=True)
    rating: Mapped[float] = mapped_column(Float)
    ranking: Mapped[int] = mapped_column(Integer, unique=True)
    review: Mapped[str] = mapped_column(String(2500), unique=True)
    img_url: Mapped[str] = mapped_column(String(1000), unique=True)

    def __repr__(self):
        return f'<Book {self.title}>'


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    result = db.session.execute(db.select(Movie).order_by(Movie.rating.desc()))
    all_movies = result.scalars().all()  # convert ScalarResult to Python List
    for i in range(len(all_movies)):
        all_movies[i].ranking = i + 100
    db.session.commit()
    for i in range(len(all_movies)):
        all_movies[i].ranking = i + 1
    db.session.commit()
    return render_template("index.html", movies=all_movies)


@app.route("/<movie_id>/update", methods=['POST', 'GET'])
def update(movie_id):
    form = RateMovieForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            movie = db.session.execute(db.select(Movie).where(Movie.id == movie_id)).scalar()
            movie.rating = request.form['rating']
            movie.review = request.form['review']
            db.session.commit()
            return redirect(url_for('home'))
    return render_template("edit.html", form=form)


@app.route("/<movie_id>/delete", methods=['POST', 'GET'])
def delete(movie_id):
    movie = db.session.execute(db.select(Movie).where(Movie.id == movie_id)).scalar()
    db.session.delete(movie)
    db.session.commit()
    return redirect(f"{url_for('home')}")


@app.route("/add", methods=['POST', 'GET'])
def add():
    global url_base
    form = AddMoveForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            url = url_base + request.form['movie_name']
            response = requests.get(url, headers=headers).json()
            movie_to_add = Movie(
                 title=response['results'][0]['title'],
                 year=response['results'][0]['release_date'][0:4],
                 description=response['results'][0]['overview'],
                 rating=request.form['rating'],
                 review=request.form['review'],
                 img_url=f"https://image.tmdb.org/t/p/w500{response['results'][0]['poster_path']}",
                 ranking=0
            )
            print(movie_to_add.id, movie_to_add.rating, movie_to_add.title, movie_to_add.review)
            db.session.add(movie_to_add)
            db.session.commit()
            return redirect(url_for('home'))
    return render_template("add.html", form=form)


if __name__ == '__main__':
    app.run(debug=True)
