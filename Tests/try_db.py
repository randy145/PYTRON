from db_init import get_conn

with get_conn() as con:
    print("Category count:", con.execute("SELECT COUNT(*) FROM categories").fetchone()[0])
    print("Product count:",  con.execute("SELECT COUNT(*) FROM products").fetchone()[0])
    print("Technician count:", con.execute("SELECT COUNT(*) FROM technicians").fetchone()[0])