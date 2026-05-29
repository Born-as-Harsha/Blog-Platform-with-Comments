from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config["SECRET_KEY"] = "blogsecret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///blog.db"

db = SQLAlchemy(app)

################ USER ################

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True
    )

    password = db.Column(
        db.String(200)
    )

################ POSTS ################

class Post(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(200)
    )

    content = db.Column(
        db.Text
    )

    user_id = db.Column(
        db.Integer
    )

################ COMMENTS ################

class Comment(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    text = db.Column(
        db.Text
    )

    post_id = db.Column(
        db.Integer
    )

    user_id = db.Column(
        db.Integer
    )

################ HOME ################

@app.route("/")

def home():

    return redirect("/login")

################ REGISTER ################

@app.route("/register", methods=["GET","POST"])

def register():

    if request.method == "POST":

        existing = User.query.filter_by(
            username=request.form["username"]
        ).first()

        if existing:

            return "Username already exists"

        user = User(

            username=request.form["username"],

            password=generate_password_hash(
                request.form["password"]
            )

        )

        db.session.add(user)

        db.session.commit()

        return redirect("/login")

    return render_template("register.html")

################ LOGIN ################

@app.route("/login", methods=["GET","POST"])

def login():

    if request.method == "POST":

        user = User.query.filter_by(
            username=request.form["username"]
        ).first()

        if user and check_password_hash(
                user.password,
                request.form["password"]):

            session["user"] = user.id

            return redirect("/dashboard")

        return "Invalid Credentials"

    return render_template("login.html")

################ LOGOUT ################

@app.route("/logout")

def logout():

    session.clear()

    return redirect("/login")

################ DASHBOARD ################

@app.route("/dashboard")

def dashboard():

    posts = Post.query.all()

    return render_template(

        "dashboard.html",

        posts=posts
    )

################ CREATE POST ################

@app.route("/create", methods=["GET","POST"])

def create():

    if request.method == "POST":

        p = Post(

            title=request.form["title"],

            content=request.form["content"],

            user_id=session["user"]

        )

        db.session.add(p)

        db.session.commit()

        return redirect("/dashboard")

    return render_template(
        "create_post.html"
    )

################ EDIT ################

@app.route("/edit/<int:id>", methods=["GET","POST"])

def edit(id):

    post = Post.query.get(id)

    if request.method == "POST":

        post.title = request.form["title"]

        post.content = request.form["content"]

        db.session.commit()

        return redirect("/dashboard")

    return render_template(

        "edit_post.html",

        post=post
    )

################ DELETE ################

@app.route("/delete/<int:id>")

def delete(id):

    post = Post.query.get(id)

    db.session.delete(post)

    db.session.commit()

    return redirect("/dashboard")

################ COMMENTS ################

@app.route("/comments/<int:id>", methods=["GET","POST"])

def comments(id):

    if request.method == "POST":

        c = Comment(

            text=request.form["comment"],

            post_id=id,

            user_id=session["user"]

        )

        db.session.add(c)

        db.session.commit()

    comments = Comment.query.filter_by(
        post_id=id
    ).all()

    post = Post.query.get(id)

    return render_template(

        "comments.html",

        comments=comments,

        post=post

    )

if __name__ == "__main__":

    with app.app_context():

        db.create_all()

    app.run(debug=True)
