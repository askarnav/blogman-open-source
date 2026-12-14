BEGIN TRANSACTION;

CREATE TABLE "blog_posts" (
    "id" SERIAL PRIMARY KEY,
    "title" VARCHAR(250) NOT NULL UNIQUE,
    "date" VARCHAR(250) NOT NULL,
    "body" TEXT NOT NULL,
    "author" VARCHAR(250) NOT NULL,
    "img_url" VARCHAR(250) NOT NULL,
    "subtitle" VARCHAR(250) NOT NULL
);

CREATE TABLE comments (
    id SERIAL PRIMARY KEY,
    post INTEGER NOT NULL,
    "user" VARCHAR(250) NOT NULL,
    comment TEXT NOT NULL
);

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
