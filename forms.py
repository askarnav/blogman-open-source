import os
import ssl
import pg8000.dbapi
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.fields.simple import TextAreaField
from wtforms.validators import DataRequired, URL, Email
from flask_ckeditor import CKEditorField

# Enforce secure SSL connection parameters required by Render
ssl_context = ssl.create_default_context()


def get_forms_db_connection():
    db_url = os.environ.get('DATABASE_URL')
    if db_url:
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
            database=dbname,
            ssl_context=ssl_context
        )
    else:
        # Fallback direct string credentials with verified SSL context
        return pg8000.dbapi.connect(
            user="askarnav",
            password="O6TWul1z7prRicgvxdGikvmTIN95siTb",
            host="://render.com",
            port=5432,
            database="posts_y0fp",
            ssl_context=ssl_context
        )


# Class Wrapper: Ensures both dict['key'] and dict.key styles work perfectly in HTML templates
class JinjaObject(dict):
    def __getattr__(self, name):
        if name in self:
            return self[name]
        raise AttributeError(f"No attribute {name}")


def fetch(post_id=None):
    data = get_forms_db_connection()
    cursor = data.cursor()
    if post_id:
        cursor.execute("SELECT * FROM blog_posts WHERE id = %s", (int(post_id),))
        raw = [cursor.fetchone()]
    else:
        cursor.execute("SELECT * FROM blog_posts")
        raw = cursor.fetchall()

    if not raw or raw[0] is None:
        cursor.close()
        data.close()
        return None if post_id else []

    # Dynamic Column Mapping: Read the exact column headers from the Postgres description header
    columns = [desc[0].lower() for desc in cursor.description]
    cursor.close()
    data.close()

    final = []
    for tup in raw:
        if tup is None:
            continue
        final.append(JinjaObject(zip(columns, tup)))

    if post_id:
        return final[0] if final else None
    return final


def fetch_comments(post_id):
    data = get_forms_db_connection()
    cursor = data.cursor()
    cursor.execute("SELECT \"user\", comment FROM comments WHERE post = %s", (int(post_id),))
    raw = cursor.fetchall()
    if not raw:
        cursor.close()
        data.close()
        return []
    columns = [desc[0].lower() for desc in cursor.description]
    cursor.close()
    data.close()
    return [JinjaObject(zip(columns, row)) for row in raw]


def fetch_users():
    data = get_forms_db_connection()
    cursor = data.cursor()
    cursor.execute("SELECT * FROM users")
    raw = cursor.fetchall()
    if not raw:
        cursor.close()
        data.close()
        return []
    columns = [desc[0].lower() for desc in cursor.description]
    cursor.close()
    data.close()
    return [JinjaObject(zip(columns, row)) for row in raw]


# --- Flask WTF Form Structures ---

class CreatePostForm(FlaskForm):
    title = StringField("Blog Post Title", validators=[DataRequired()])
    subtitle = StringField("Subtitle", validators=[DataRequired()])
    img_url = StringField("Blog Image URL", validators=[DataRequired(), URL()])
    body = CKEditorField("Blog Content", validators=[DataRequired()])
    submit = SubmitField("Submit Post")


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
