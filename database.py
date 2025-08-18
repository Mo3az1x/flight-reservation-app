import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "flights.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            flight_number TEXT NOT NULL,
            departure TEXT NOT NULL,
            destination TEXT NOT NULL,
            date TEXT NOT NULL,
            seat_number TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def create_reservation(data: dict):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO reservations (name, flight_number, departure, destination, date, seat_number)
        VALUES (:name, :flight_number, :departure, :destination, :date, :seat_number)
    """, data)
    conn.commit()
    conn.close()

def list_reservations(filter_text: str = ""):
    conn = get_conn()
    cur = conn.cursor()
    if filter_text:
        like = f"%{filter_text}%"
        cur.execute("""
            SELECT * FROM reservations
            WHERE name LIKE ? OR flight_number LIKE ? OR departure LIKE ? OR destination LIKE ?
            ORDER BY id DESC
        """, (like, like, like, like))
    else:
        cur.execute("SELECT * FROM reservations ORDER BY id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_reservation(res_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM reservations WHERE id = ?", (res_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def update_reservation(res_id: int, data: dict):
    conn = get_conn()
    cur = conn.cursor()
    data = dict(data)
    data["id"] = res_id
    cur.execute("""
        UPDATE reservations SET
            name=:name,
            flight_number=:flight_number,
            departure=:departure,
            destination=:destination,
            date=:date,
            seat_number=:seat_number
        WHERE id=:id
    """, data)
    conn.commit()
    conn.close()

def delete_reservation(res_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM reservations WHERE id=?", (res_id,))
    conn.commit()
    conn.close()
