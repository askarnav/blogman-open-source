import os
import pg8000.dbapi
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.fields.simple import TextAreaField
from wtforms.validators import DataRequired, URL, Email
from flask_ckeditor import CKEditorField

class CreatePostForm(FlaskForm):
    title = StringField("Blog Post Title", validators=[DataRequired()])
    subtitle = StringField("Subtitle", validators=[DataRequired()])
    img_url = StringField("Blog Image URL", validators=[DataRequired(), URL()])
    body = CKEditorField("Blog Content", validators=[DataRequired()])
    submit = SubmitField("Submit Post")

# Helper Connection Engine: Handles secure environment variables from Render
def get_forms_db_connection():
    db_url = os.environ.get('DATABASE_URL')
    if db_url:
        clean_url = db_url.replace("postgresql://", "")
        auth, rest = clean_url.split("@")
        user, password = auth.split(":")
        host_port, dbname = rest.split("/")
        host, port = host_port.split(":")
        return pg8000.dbapi.connect(user=user, password=password, host=host, port=int(port), database=dbname)
    else:
        return pg8000.dbapi.connect(
            user="posts_fuui_user",
            password="YOUR_ROTATED_PASSWORD",
            host="://render.com",
            port=5432,
            database="posts_fuui"
        )

def fetch(post_id=None):
    data = get_forms_db_connection()
    cursor = data.cursor()

    if post_id:
        cursor.execute("SELECT * FROM blog_posts WHERE id = %s", (post_id,))
        raw = [cursor.fetchone()]
    else:
        cursor.execute("SELECT * FROM blog_posts")
        raw = cursor.fetchall()

    data.close()

    final = []
    # Ensure this matches the exact sequence of columns in your PostgreSQL table dump!
    objects = ["id", "title", "date", "body", "author", "img_url", "subtitle"]

    for tup in raw:
        if tup is None or tup[0] is None:
            continue
        new_dict = {}
        i = -1
        for obj in tup:
            i += 1
            if i < len(objects):
                new_dict[objects[i]] = obj
        final.append(new_dict)

    # FIX: Correctly return the dictionary item instead of the list wrapper
    if post_id:
        return final[0] if final else None
    return final



def fetch_comments(post_id):
    data = get_forms_db_connection()
    conn = data.cursor()

    # Wrapped the reserved keyword "user" in double quotes
    conn.execute("SELECT \"user\", comment FROM comments WHERE post = %s", (post_id,))
    raw = conn.fetchall()
    data.close()

    final = []
    objects = ["user", "comment"]

    for tup in raw:
        new_dict = {}
        i = -1
        for content in tup:
            i += 1
            new_dict[objects[i]] = content
        final.append(new_dict)

    return final


def fetch_users():
    data = get_forms_db_connection()
    cursor = data.cursor()

    cursor.execute("SELECT * FROM users")
    raw = cursor.fetchall()
    data.close()

    final = []
    objects = ["id", "name", "code", "email"]

    for tup in raw:
        new_dict = {}
        i = -1
        for x in tup:
            i += 1
            new_dict[objects[i]] = x
        final.append(new_dict)

    return final


class ContactForm(FlaskForm):
    name = StringField("Enter your name:", [DataRequired()])
    email = StringField("Enter your email-id:", [DataRequired(), Email()])
    phone = StringField("Enter your contact number:", [DataRequired()])
    message = TextAreaField("Enter your message:", [DataRequired()])
    submit = SubmitField("Send Message")


class Register(FlaskForm):
    name = StringField("Enter your name:", [DataRequired()])
    email = StringField("Enter your email-id:", [DataRequired(), Email()])
    code = PasswordField("Enter your password:", [DataRequired()])
    submit = SubmitField("Create User")


class LoginForm(FlaskForm):
    email = StringField("Enter your email address: ", [DataRequired()])
    code = PasswordField("Enter your password: ", [DataRequired()])
    submit = SubmitField("Login")


class Comment(FlaskForm):
    comment = CKEditorField("Enter the comment: ", [DataRequired()])
    submit = SubmitField("Comment")
