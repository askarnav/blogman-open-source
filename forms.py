from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.fields.simple import TextAreaField
from wtforms.validators import DataRequired, URL, Email
from flask_ckeditor import CKEditorField
import sqlite3


class CreatePostForm(FlaskForm):
    title = StringField("Blog Post Title", validators=[DataRequired()])
    subtitle = StringField("Subtitle", validators=[DataRequired()])
    img_url = StringField("Blog Image URL", validators=[DataRequired(), URL()])
    body = CKEditorField("Blog Content", validators=[DataRequired()])
    submit = SubmitField("Submit Post")


def fetch(post_id=None):
    data = sqlite3.connect("instance/posts.db")
    cursor = data.cursor()

    if post_id:
        cursor.execute("SELECT * FROM blog_posts WHERE id = ?", (post_id,))
        raw = [cursor.fetchone()]
    else:
        cursor.execute("SELECT * FROM blog_posts")
        raw = cursor.fetchall()

    data.close()

    final = []
    objects = ["id", "title", "date", "body", "author", "img_url", "subtitle"]


    for tup in raw:
        if tup is None:
            continue
        new_dict = {}
        i = -1
        for obj in tup:
            i += 1
            new_dict[objects[i]] = obj
        final.append(new_dict)

    return final[0] if post_id else final


def fetch_comments(post_id):
    data = sqlite3.connect("instance/posts.db")
    conn = data.cursor()

    # Changed post_id to post to match your exact DB layout
    conn.execute("SELECT user, comment FROM comments WHERE post = ?", (post_id,))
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
    data = sqlite3.connect("instance/users.db")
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


