import os
import psycopg2
from datetime import date
from flask import Flask, abort, session, render_template, redirect, url_for, flash, request
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
from flask_login import UserMixin, login_user, LoginManager, current_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from forms import CreatePostForm, fetch, ContactForm, Register, LoginForm, Comment, fetch_comments

app = Flask(__name__)
app.config['SECRET_KEY'] = 'MyVerySecretKeyForTaskly2026Andialsousethiskeyforblogman-759jandistudeinclass7cintheyar2026pleasedonotsharethissecretkeywithanyoneintheworlthankyou'
ckeditor = CKEditor(app)
Bootstrap5(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

DSN = 'postgresql://posts_fuui_user:D9VjVBMC5qvlIzx2t7rAv1KC4aFfjp0V@dpg-d9li63u7bikc7393dhp0-a.oregon-postgres.render.com/posts_fuui'

def get_db_connection():
    return psycopg2.connect(DSN)

class JinjaObject(dict):
    def __getattr__(self, name):
        if name in self:
            return self[name]
        raise AttributeError(f"No attribute {name}")

def fetch_all_as_dict(cursor):
    rows = cursor.fetchall()
    if not cursor.description:
        return []
    columns = [desc[0].lower() for desc in cursor.description]
    return [JinjaObject(zip(columns, row)) for row in rows]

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


# noinspection PyNoneFunctionAssignment
@login_manager.user_loader
def load_user(user_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT id, username, email FROM blog_users WHERE id = %s", (int(user_id),))
    tup = cursor.fetchone()
    cursor.close()
    conn_id = db.close()
    if tup:
        db_id, db_name, db_email = tup
        return User(user_id=db_id, name=db_name, email=db_email)
    return None

@app.route('/register', methods=["POST", "GET"])
def register():
    form = Register()
    if form.validate_on_submit():
        name = form.name.data
        code = form.code.data
        password = generate_password_hash(code)
        email = form.email.data
        db = get_db_connection()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO blog_users (username, code, email) VALUES (%s, %s, %s)",
                (name, password, email)
            )
            db.commit()
            cursor.execute("SELECT id FROM blog_users WHERE email = %s", (email,))
            user_id_row = cursor.fetchone()
            cursor.close()
            db.close()
            if user_id_row:
                user_id, = user_id_row
                user_obj = User(user_id=user_id, name=name, email=email)
                login_user(user_obj)
                session["user_name"] = name
                return redirect(url_for('get_all_posts'))
        except Exception:
            cursor.close()
            db.close()
            flash("Registration processing encountered a database error.")
            return redirect(url_for('register'))
    return render_template("register.html", form=form)

@app.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        code = form.code.data
        email = form.email.data
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT id, username, code, email FROM blog_users WHERE email = %s", (email,))
        row = cursor.fetchone()
        cursor.close()
        db.close()
        if row is None:
            flash("Incorrect E-mail!")
            return redirect(url_for('login'))
        else:
            db_id, db_name, db_hashed_code, db_email = row
            if check_password_hash(db_hashed_code, code):
                user_obj = User(user_id=db_id, name=db_name, email=db_email)
                login_user(user_obj)
                session["user_name"] = db_name
                return redirect(url_for('get_all_posts'))
            else:
                flash("Incorrect password!")
                return redirect(url_for('login'))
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
    cursor.execute('SELECT id, title, subtitle, body, author, img_url, date FROM blog_posts')
    posts = fetch_all_as_dict(cursor)
    cursor.close()
    db.close()
    return render_template("index.html", all_posts=posts)

@app.route("/post/<int:post_id>", methods=['POST', 'GET'])
def show_post(post_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute('SELECT id, title, subtitle, body, author, img_url, date FROM blog_posts WHERE id = %s', (int(post_id),))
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
@login_required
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
        return redirect(url_for('get_all_posts'))
    return render_template("make-post.html", form=form)

@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@login_required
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
@login_required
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

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS blog_users (
            id SERIAL PRIMARY KEY, 
            username VARCHAR(150) NOT NULL, 
            email VARCHAR(150) NOT NULL UNIQUE, 
            code TEXT NOT NULL
        )
    """)
    conn.commit()
    cur.close()
    conn.close()


init_db()

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
