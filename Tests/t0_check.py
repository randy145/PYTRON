from db_init import get_conn
with get_conn() as con:
    print("OK. tables:", [r["name"] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")])