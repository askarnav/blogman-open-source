import pg8000.dbapi

print("Attempting to connect to Render and build tables...")

conn = pg8000.dbapi.connect(
    user="posts_fuui_user",
    password="D9VjVBMC5qvlIzx2t7rAv1KC4aFfjp0V",
    host="dpg-d9li63u7bikc7393dhp0-a.oregon-postgres.render.com",
    port=5432,
    database="posts_fuui"
)
cursor = conn.cursor()

# 1. Users Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    code VARCHAR(255) NOT NULL
);
""")

# 2. Blog Posts Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS blog_posts (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    subtitle VARCHAR(255),
    date VARCHAR(100),
    body TEXT,
    author VARCHAR(255),
    img_url VARCHAR(500)
);
""")

# 3. Comments Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    post INTEGER REFERENCES blog_posts(id) ON DELETE CASCADE,
    "user" VARCHAR(255) NOT NULL,
    comment TEXT NOT NULL
);
""")

# 4. Contact Messages Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS contact_messages (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    phone VARCHAR(100),
    email VARCHAR(255),
    message TEXT
);
""")

conn.commit()
print("All database structures built successfully inside your Render instance!")
cursor.close()
conn.close()
