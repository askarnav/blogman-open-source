import sqlite3
import psycopg2

PG_URL = "postgresql://neondb_owner:npg_FS5lRjLJQ1pZ@ep-patient-silence-bib456p0.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"
DB_FILES = ["instance/posts.db", "instance/users.db"]

def map_type(sqlite_type):
    t = (sqlite_type or "").upper()
    if "INT" in t:
        return "INTEGER"
    if "REAL" in t or "FLOA" in t or "DOUB" in t:
        return "DOUBLE PRECISION"
    if "BLOB" in t:
        return "BYTEA"
    return "TEXT"

pg_conn = psycopg2.connect(PG_URL)
pg_cur = pg_conn.cursor()

for db_path in DB_FILES:
    sq_conn = sqlite3.connect(db_path)
    sq_cur = sq_conn.cursor()
    tables = [r[0] for r in sq_cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()]
    print(f"{db_path} -> Found tables: {tables}")

    for table in tables:
        cols_info = sq_cur.execute(f'PRAGMA table_info("{table}")').fetchall()
        pk_cols = [c for c in cols_info if c[5] > 0]
        single_int_pk = len(pk_cols) == 1 and "INT" in (pk_cols[0][2] or "").upper()

        col_defs = []
        col_names = []
        for _, name, ctype, notnull, _, pk in cols_info:
            col_names.append(f'"{name}"')
            if single_int_pk and pk == 1:
                col_defs.append(f'"{name}" SERIAL PRIMARY KEY')
            else:
                pg_type = map_type(ctype)
                nn = " NOT NULL" if notnull else ""
                col_defs.append(f'"{name}" {pg_type}{nn}')

        pg_cur.execute(f'DROP TABLE IF EXISTS "{table}" CASCADE;')
        pg_cur.execute(f'CREATE TABLE "{table}" ({", ".join(col_defs)});')

        rows = sq_cur.execute(f'SELECT * FROM "{table}"').fetchall()
        if rows:
            placeholders = ", ".join(["%s"] * len(col_names))
            insert_sql = f'INSERT INTO "{table}" ({", ".join(col_names)}) VALUES ({placeholders})'
            pg_cur.executemany(insert_sql, rows)

            if single_int_pk:
                pk_name = pk_cols[0][1]
                pg_cur.execute(
                    f"SELECT setval(pg_get_serial_sequence('\"{table}\"', '{pk_name}'), COALESCE(MAX(\"{pk_name}\"), 1)) FROM \"{table}\";"
                )

        print(f"  Uploaded {table} ({len(rows)} rows)")

pg_conn.commit()
pg_cur.close()
pg_conn.close()
print("Migration complete")
