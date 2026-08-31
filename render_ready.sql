BEGIN TRANSACTION;

CREATE TABLE "blog_posts" (
    "id" INTEGER NOT NULL,
    "title" VARCHAR(250) NOT NULL,
    "date" VARCHAR(250) NOT NULL,
    "body" TEXT NOT NULL,
    "author" VARCHAR(250) NOT NULL,
    "img_url" VARCHAR(250) NOT NULL,
    "subtitle" VARCHAR(250) NOT NULL,
    UNIQUE("title"),
    PRIMARY KEY("id")
);

INSERT INTO "blog_posts" VALUES(2,'Lego is fun','July 19, 2023','<p><strong>Lego</strong> (</p>','Arav Pant','https://wikimedia.org yourself');
INSERT INTO "blog_posts" VALUES(3,'Python Trivia','July 20, 2023','<p><strong>Monty Python</strong></p>','Jack Bauer','https://wikimedia.org did the name come from?');

CREATE TABLE comments(
    post INTEGER NOT NULL,
    "user" VARCHAR(250) NOT NULL,
    comment TEXT NOT NULL
);

INSERT INTO "comments" VALUES(2,'Arnav Somani','I love lego and your post too!');

-- Core system fixes: Missing relations tables added
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(250) NOT NULL,
    email VARCHAR(250) UNIQUE NOT NULL,
    code VARCHAR(250) NOT NULL
);

CREATE TABLE contact_messages (
    id SERIAL PRIMARY KEY,
    name VARCHAR(250) NOT NULL,
    phone VARCHAR(50),
    email VARCHAR(250) NOT NULL,
    message TEXT NOT NULL
);

COMMIT;
