from datetime import date
from flask import Flask, abort, session, render_template, redirect, url_for, flash, request
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from forms import CreatePostForm, fetch, ContactForm, Register, LoginForm, Comment, fetch_comments

print(generate_password_hash("Arnav2814@"))


app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
ckeditor = CKEditor(app)
Bootstrap5(app)


login = LoginManager()
login.init_app(app)
login.login_view = 'login'


class User(UserMixin):
    def __init__(self, user_id, name, email):
        # Enforce that self.id is a string as required by Flask-Login specifications
        self.id = str(user_id)
        self.name = name
        self.email = email


@login.user_loader
def load_user(user_id):
    data = sqlite3.connect("instance/users.db")
    cursor = data.cursor()
    cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
    tup = cursor.fetchone()
    data.close()

    if tup:
        return User(user_id=tup[0], name=tup[1], email=tup[2])
    return None


@app.route('/register', methods=["POST", "GET"])
def register():
    form = Register()
    if form.validate_on_submit():
        name = form.name.data
        code = form.code.data
        password = generate_password_hash(code, salt_length=8)
        email = form.email.data

        data = sqlite3.connect("instance/users.db")
        conn = data.cursor()

        try:
            conn.execute(
                "INSERT INTO users (name, code, email) VALUES (?, ?, ?)",
                (name, password, email)
            )
            data.commit()

            user_id = conn.lastrowid
            data.close()

            user_obj = User(user_id=user_id, name=name, email=email)
            login_user(user_obj)

            session["user_name"] = name
            return redirect(url_for('get_all_posts'))

        except sqlite3.IntegrityError:
            flash("A user with this name, password or email already exists in our database!")
            data.close()

    return render_template("register.html", form=form)


@app.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        code = form.code.data
        email = form.email.data

        db = sqlite3.connect("instance/users.db")
        cur = db.cursor()

        cur.execute(
            "SELECT id, name, code, email FROM users WHERE email=?",
            (email,)
        )
        row = cur.fetchone()
        db.close()

        if row is None:
            flash("Incorrect E-mail!")
        else:
            db_id, db_name, db_password_hash, db_email = row

            if check_password_hash(db_password_hash, code):
                user_obj = User(user_id=db_id, name=db_name, email=db_email)
                login_user(user_obj)

                session["user_name"] = db_name
                return redirect(url_for('get_all_posts'))
            else:
                flash("Incorrect password!")

    return render_template("login.html", form=form)




@app.route('/logout')
def logout():
    session.clear()
    logout_user()
    return redirect(url_for('get_all_posts'))



@app.route('/')
def get_all_posts():
    conn = sqlite3.connect('instance/posts.db')
    conn.row_factory = sqlite3.Row
    posts = conn.execute('SELECT * FROM blog_posts').fetchall()
    conn.close()
    return render_template("index.html", all_posts=posts)



@app.route("/post/<int:post_id>", methods=['POST', 'GET'])
def show_post(post_id):
    connection = sqlite3.connect('instance/posts.db')
    connection.row_factory = sqlite3.Row
    requested_post = connection.execute('SELECT * FROM blog_posts WHERE id = ?', (post_id,)).fetchone()
    connection.close()

    if requested_post is None:
        abort(404)

    form = Comment()
    comments = fetch_comments(post_id)

    if session.get("user_name"):
        if form.validate_on_submit():
            user_name = session["user_name"]
            comment_text = form.comment.data

            data = sqlite3.connect("instance/posts.db")
            conn = data.cursor()


            conn.execute(
                "INSERT INTO comments (post, user, comment) VALUES (?, ?, ?)",
                (post_id, user_name, comment_text)
            )

            data.commit()
            data.close()
            return redirect(url_for('show_post', post_id=post_id))

    return render_template("post.html", post=requested_post, form=form, comments=comments)


@app.route("/new-post", methods=["GET", "POST"])
def add_new_post():
    form = CreatePostForm()
    if form.validate_on_submit():
        database = sqlite3.connect('instance/posts.db')
        database.execute(
            'INSERT INTO blog_posts (title, subtitle, body, img_url, author, date) VALUES (?, ?, ?, ?, ?, ?)',
            (
                form.title.data,
                form.subtitle.data,
                form.body.data,
                form.img_url.data,
                "Author Name",  # Placeholder since user authentication/current_user is not fully configured yet
                date.today().strftime("%B %d, %Y")
            )
        )
        database.commit()
        database.close()
        return redirect(url_for("get_all_posts"))
    return render_template("make-post.html", form=form)



# noinspection PyShadowingNames
@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    post = fetch(post_id)
    if post is None:
        abort(404)


    # CREATE FORM
    edit_form = CreatePostForm(
        title=post['title'],
        subtitle=post['subtitle'],
        img_url=post['img_url'],
        author=post['author'],
        body=post['body']
    )

    if edit_form.validate_on_submit():
        conn = sqlite3.connect('instance/posts.db')
        conn.execute(
            'UPDATE blog_posts SET title = ?, subtitle = ?, img_url = ?, body = ? WHERE id = ?',
            (
                edit_form.title.data,
                edit_form.subtitle.data,
                edit_form.img_url.data,
                edit_form.body.data,
                post_id
            )
        )
        conn.commit()
        conn.close()
        return redirect(url_for("show_post", post_id=post_id, users=current_user))

    return render_template("make-post.html", form=edit_form, is_edit=True)



@app.route("/delete/<int:post_id>")
def delete_post(post_id):
    conn = sqlite3.connect('instance/posts.db')
    conn.execute('DELETE FROM blog_posts WHERE id = ?', (post_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('get_all_posts'))


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if request.method == "POST":
        name = request.form.get("name")
        phone = request.form.get("contact")
        email = request.form.get("email")
        message = request.form.get("message")

        with open("log.txt", "a") as file:
            file.write(
                f"Name = {name}\n"
                f"Phone = {phone}\n"
                f"E-Mail = {email}\n"
                f"Message = {message}\n"
                f"-----------------------------------------------------\n"
            )

        return redirect(url_for('get_all_posts'))

    return render_template("contact.html", form=form)







class Err:
    def __init__(self):
        self.__str__()

    def __repr__(self):
        return "<obj.main@errorhandler>"

    def __str__(self):
        return "errorhandler.arnavsomani.flask.server:???localhost:5003?////errorhandler.py.handle_exception-askarnav2-26-pybughelper.server_stringg"


error = Err()
print(error)
print(repr(error))
print(str(error))


@app.errorhandler(Exception)
def handle(Error):
    # noinspection PyShadowingNames
    error = Err()
    print(repr(error))
    print(str(error))
    with open("error.txt", "a+", encoding="utf-8") as log:
        log.write(f"Error caught: {str(Error)}\n-------------------------\n")

    return render_template("500.html"), 500



if __name__ == "__main__":
    app.run(debug=False, port=5003)
