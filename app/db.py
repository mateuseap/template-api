import os
from pathlib import Path

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

URL = os.environ.get("DATABASE_URL")

# None when the project was created without a database.
pool = ConnectionPool(URL, min_size=1, max_size=10, open=False, kwargs={"row_factory": dict_row}) if URL else None


def migrate():
    """Runs each file of migrations/ once, in the order of the names. Two copies starting together wait for each other."""
    if not pool:
        return print("No DATABASE_URL: everything is kept in memory", flush=True)
    pool.open(wait=True, timeout=30)
    with pool.connection() as conn:
        conn.execute("select pg_advisory_xact_lock(20261224)")
        conn.execute("create table if not exists migration (name text primary key, at timestamptz not null default now())")
        done = {row["name"] for row in conn.execute("select name from migration")}
        for file in sorted((Path(__file__).parent / "migrations").glob("*.sql")):
            if file.name not in done:
                conn.execute(file.read_text())
                conn.execute("insert into migration (name) values (%s)", [file.name])
                print(f"Migration {file.name}", flush=True)


def reachable():
    if not pool:
        return True
    try:
        with pool.connection(timeout=3) as conn:
            conn.execute("select 1")
        return True
    except Exception:
        return False


def close():
    if pool:
        pool.close()


def rows(sql, *values):
    with pool.connection() as conn:
        return conn.execute(sql, values).fetchall()
