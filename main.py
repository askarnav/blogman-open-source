from datetime import date
from flask import Flask, abort, session, render_template, redirect, url_for, flash, request
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
# noinspection PyUnusedImports
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user
import pg8000.dbapi
from werkzeug.security import generate_password_hash, check_password_hash
from forms import CreatePostForm, fetch, ContactForm, Register, LoginForm, Comment, fetch_comments
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get("FLASK_KEY", "fallback-secret-string-key")
ckeditor = CKEditor(app)
Bootstrap5(app)

login = LoginManager()
login.init_app(app)
login.login_view = 'login'


def get_db_connection():
    db_url = os.environ.get('DATABASE_URL')
    if db_url:
        # Securely handle both internal and external connection string variations
        clean_url = db_url.replace("postgresql://", "")
        auth, rest = clean_url.split("@")
        user, password = auth.split(":")
        host_port, dbname = rest.split("/")

        if ":" in host_port:
            host, port = host_port.split(":")
            port = int(port)
        else:
            host = host_port
            port = 5432

        return pg8000.dbapi.connect(
            user=user,
            password=password,
            host=host,
            port=port,
            database=dbname
        )
    else:
        return pg8000.dbapi.connect(
            user="posts_fuui_user",
            password="YOUR_ROTATED_PASSWORD",
            host="://render.com",
            port=5432,
            database="posts_fuui"
        )


class JinjaObject(dict):
    def __getattr__(self, name):
        if name in self:
            return self[name]
        raise AttributeError(f"No attribute {name}")


def fetch_all_as_dict(cursor):
    if not cursor.description:
        return []
    columns = [desc[0].lower() for desc in cursor.description]
    return [JinjaObject(zip(columns, row)) for row in cursor.fetchall()]


def fetch_one_as_dict(cursor):
    row = cursor.fetchone()
    if not row or not cursor.description:
        return None
    columns = [desc[0].lower() for desc in cursor.description]
    return JinjaObject(zip(columns, row))


class User(UserMixin):
    def __init__(self, user_id, name, email):
        self.id = str(user_id)
        self.name = name
        self.email = email


@login.user_loader
def load_user(user_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT id, name, email FROM users WHERE id = %s", (int(user_id),))
    tup = cursor.fetchone()
    db.close()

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

        db = get_db_connection()
        cursor = db.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, code, email) VALUES (%s, %s, %s)",
                (name, password, email)
            )
            db.commit()

            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            user_id_row = cursor.fetchone()
            user_id = user_id_row[0] if user_id_row else None
            cursor.close()
            db.close()

            user_obj = User(user_id=user_id, name=name, email=email)
            login_user(user_obj)

            session["user_name"] = name
            return redirect(url_for('get_all_posts'))

        except Exception:
            flash("Registration processing encountered a database error.")
            cursor.close()
            db.close()

    return render_template("register.html", form=form)


@app.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        code = form.code.data
        email = form.email.data

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT id, name, code, email FROM users WHERE email = %s", (email,))
        row = cursor.fetchone()

        if row is None:
            flash("Incorrect E-mail!")
            cursor.close()
            db.close()
        else:
            columns = [desc[0].lower() for desc in cursor.description]
            user_data = dict(zip(columns, row))
            cursor.close()
            db.close()

            if check_password_hash(user_data['code'], code):
                user_obj = User(user_id=user_data['id'], name=user_data['name'], email=user_data['email'])
                login_user(user_obj)
                session["user_name"] = user_data['name']
                return redirect(url_for('get_all_posts'))
            else:
                flash("Incorrect password!")

    return render_template("login.html", form=form)


@app.route('/logout')
def logout():
    session.clear()
    session["user_name"] = ""
    logout_user()
    return redirect(url_for('get_all_posts'))


@app.route('/')
def get_all_posts():
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM blog_posts')
    posts = fetch_all_as_dict(cursor)
    cursor.close()
    db.close()
    return render_template("index.html", all_posts=posts)


@app.route("/post/<int:post_id>", methods=['POST', 'GET'])
def show_post(post_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM blog_posts WHERE id = %s', (int(post_id),))
    requested_post = fetch_one_as_dict(cursor)
    cursor.close()
    db.close()

    if requested_post is None:
        abort(404)

    form = Comment()
    comments = fetch_comments(post_id)

    if session.get("user_name"):
        if form.validate_on_submit():
            user_name = session["user_name"]
            comment_text = form.comment.data

            db = get_db_connection()
            cursor = db.cursor()
            cursor.execute(
                "INSERT INTO comments (post, \"user\", comment) VALUES (%s, %s, %s)",
                (int(post_id), user_name, comment_text)
            )
            db.commit()
            cursor.close()
            db.close()
            return redirect(url_for('show_post', post_id=post_id))

    return render_template("post.html", post=requested_post, form=form, comments=comments)


@app.route("/new-post", methods=["GET", "POST"])
def add_new_post():
    form = CreatePostForm()
    if form.validate_on_submit():
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            'INSERT INTO blog_posts (title, subtitle, body, img_url, author, date) VALUES (%s, %s, %s, %s, %s, %s)',
            (
                form.title.data,
                form.subtitle.data,
                form.body.data,
                form.img_url.data,
                session["user_name"],
                date.today().strftime("%B %d, %Y")
            )
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("get_all_posts"))
    return render_template("make-post.html", form=form)


@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    post = fetch(post_id)
    if post is None:
        abort(404)

    edit_form = CreatePostForm(
        title=post['title'],
        subtitle=post['subtitle'],
        img_url=post['img_url'],
        author=post['author'],
        body=post['body']
    )

    if edit_form.validate_on_submit():
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            'UPDATE blog_posts SET title = %s, subtitle = %s, img_url = %s, body = %s WHERE id = %s',
            (
                edit_form.title.data,
                edit_form.subtitle.data,
                edit_form.img_url.data,
                edit_form.body.data,
                int(post_id)
            )
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("show_post", post_id=post_id))

    return render_template("make-post.html", form=edit_form, is_edit=True)


@app.route("/delete/<int:post_id>")
def delete_post(post_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute('DELETE FROM blog_posts WHERE id = %s', (int(post_id),))
    db.commit()
    cursor.close()
    db.close()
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

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO contact_messages (name, phone, email, message) VALUES (%s, %s, %s, %s)",
            (name, phone, email, message)
        )
        db.commit()
        cursor.close()
        db.close()

        flash("Your message was sent successfully!")
        return redirect(url_for('get_all_posts'))

    return render_template("contact.html", form=form)





print(current_user)

class Err:
    def __init__(self):
        print(self.__str__())

    def __repr__(self):
        return "<object.err at main-askarnav2026-errorhandler-proff-consolemode-error-Err>"

    def __str__(self):
        return "Err Class.error-handler.askarnav2026-blogman"


err = Err()
print(repr(err), "\n", str(Err))

import sys
import traceback
from flask import render_template


@app.errorhandler(Exception)
def handle_global_exception(e):
    tb = traceback.format_exc()

    log_payload = (
        "\n"
        "=================== LIVE APP EXCEPTION ===================\n"
        f"Exception Type: {type(e).__name__}\n"
        f"Exception Message: {str(e)}\n"
        f"Traceback:\n{tb}"
        "==========================================================\n"
    )

    sys.stderr.write(log_payload)
    sys.stderr.flush()

    return render_template("login.html"), 500


if __name__ == '__main__':
    app.run(debug=True)
