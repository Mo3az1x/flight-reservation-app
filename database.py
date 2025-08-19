import os, sqlite3, hashlib, shutil

# Use a DB path outside of OneDrive to avoid sync locks on Windows
APP_DIR = os.path.join(os.path.expanduser("~"), ".skybooker")
os.makedirs(APP_DIR, exist_ok=True)
DB_PATH = os.path.join(APP_DIR, "flights.db")

# Migrate existing DB from project directory (likely under OneDrive) if present
_old_db = os.path.join(os.path.dirname(__file__), "flights.db")
if os.path.exists(_old_db) and not os.path.exists(DB_PATH):
    try:
        shutil.copy2(_old_db, DB_PATH)
    except Exception:
        pass

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Reduce lock errors
    try:
        conn.execute("PRAGMA journal_mode=WAL")
    except Exception:
        pass
    conn.execute("PRAGMA busy_timeout=10000")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    conn = get_conn(); cur = conn.cursor()
    # reservations table (add columns via migration if needed)
    cur.execute("""CREATE TABLE IF NOT EXISTS reservations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        flight_number TEXT NOT NULL,
        departure TEXT NOT NULL,
        destination TEXT NOT NULL,
        date TEXT NOT NULL,
        seat_number TEXT NOT NULL
    )""")
    # Add new columns if missing
    _ensure_column(cur,"reservations","price","REAL","0")
    _ensure_column(cur,"reservations","user_id","INTEGER","NULL")

    # users table
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )""")

    # flights table
    cur.execute("""CREATE TABLE IF NOT EXISTS flights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        flight_number TEXT NOT NULL,
        departure TEXT NOT NULL,
        destination TEXT NOT NULL,
        date TEXT NOT NULL,
        price REAL NOT NULL,
        total_seats INTEGER NOT NULL,
        UNIQUE(flight_number,date)
    )""")

    conn.commit()
    _seed_flights(conn)
    _seed_users(conn)
    # Add indexes/constraints
    cur = conn.cursor()
    # Deduplicate existing conflicting reservations prior to adding unique index
    _dedupe_reservations(conn)
    try:
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_res_unique_seat ON reservations(flight_number, date, seat_number)")
    except sqlite3.IntegrityError:
        # As a safety net, attempt dedupe once more and retry
        _dedupe_reservations(conn)
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_res_unique_seat ON reservations(flight_number, date, seat_number)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_res_user ON reservations(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_flight_search ON flights(departure, destination, date)")
    conn.commit(); conn.close()

def _ensure_column(cur, table, column, coltype, default_expr="NULL"):
    cur.execute(f"PRAGMA table_info({table})")
    cols=[r[1] for r in cur.fetchall()]
    if column not in cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {coltype} DEFAULT {default_expr}")

def create_reservation(data):
    conn=get_conn(); cur=conn.cursor()
    payload=dict(data)
    if 'price' not in payload or payload['price']=="": payload['price']=0
    if 'user_id' not in payload: payload['user_id']=None
    try:
        cur.execute("INSERT INTO reservations (name,flight_number,departure,destination,date,seat_number,price,user_id) VALUES (:name,:flight_number,:departure,:destination,:date,:seat_number,:price,:user_id)",payload)
        conn.commit()
    except sqlite3.IntegrityError as e:
        conn.rollback()
        msg=str(e)
        if "idx_res_unique_seat" in msg or "UNIQUE" in msg:
            raise Exception("Seat already booked for this flight and date. Please choose another seat.")
        raise
    finally:
        conn.close()

def list_reservations(filter_text="", user_id=None):
    conn=get_conn(); cur=conn.cursor()
    base="SELECT * FROM reservations"
    params=[]; wheres=[]
    if user_id is not None:
        wheres.append("user_id = ?"); params.append(user_id)
    if filter_text:
        like=f"%{filter_text}%"; wheres.append("(name LIKE ? OR flight_number LIKE ? OR departure LIKE ? OR destination LIKE ?)"); params.extend([like,like,like,like])
    if wheres: base += " WHERE " + " AND ".join(wheres)
    base += " ORDER BY id DESC"
    cur.execute(base,tuple(params))
    rows=[dict(r) for r in cur.fetchall()]; conn.close(); return rows

def get_reservation(res_id):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT * FROM reservations WHERE id=?",(res_id,))
    row=cur.fetchone(); conn.close(); return dict(row) if row else None

def update_reservation(res_id,data):
    conn=get_conn(); cur=conn.cursor(); payload=dict(data); payload['id']=res_id
    if 'price' not in payload or payload['price']=="": payload['price']=0
    try:
        cur.execute("UPDATE reservations SET name=:name,flight_number=:flight_number,departure=:departure,destination=:destination,date=:date,seat_number=:seat_number,price=:price WHERE id=:id",payload)
        conn.commit()
    except sqlite3.IntegrityError as e:
        conn.rollback(); raise
    finally:
        conn.close()

def delete_reservation(res_id):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("DELETE FROM reservations WHERE id=?",(res_id,))
    conn.commit(); conn.close()

# ---------------- Authentication -----------------
def _hash_password(pw:str): return hashlib.sha256(pw.encode('utf-8')).hexdigest()

def create_user(username:str,password:str):
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("INSERT INTO users (username,password_hash) VALUES (?,?)",(username,_hash_password(password)))
        conn.commit(); uid=cur.lastrowid; return uid
    except sqlite3.IntegrityError as e:
        conn.rollback(); raise Exception("Username already exists")
    finally:
        conn.close()

def authenticate_user(username:str,password:str):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=?",(username,))
    row=cur.fetchone(); conn.close()
    if not row: return None
    return dict(row) if row["password_hash"]==_hash_password(password) else None

# ---------------- Flights & Seats -----------------
def _seed_flights(conn):
    cur=conn.cursor(); cur.execute("SELECT COUNT(*) FROM flights"); count=cur.fetchone()[0]
    if count>0: return
    sample=[
        ("SKY101","Cairo","Dubai","2025-01-15",350.0,120),
        ("SKY202","Cairo","Riyadh","2025-01-16",280.0,100),
        ("SKY303","Dubai","London","2025-01-20",620.0,150),
        ("SKY404","New York","Paris","2025-01-25",540.0,180),
        ("SKY505","Cairo","Jeddah","2025-01-18",220.0,90)
    ]
    cur.executemany("INSERT INTO flights (flight_number,departure,destination,date,price,total_seats) VALUES (?,?,?,?,?,?)",sample)

def list_flights(filter_text=""):
    conn=get_conn(); cur=conn.cursor()
    if filter_text:
        like=f"%{filter_text}%"; cur.execute("SELECT * FROM flights WHERE flight_number LIKE ? OR departure LIKE ? OR destination LIKE ? ORDER BY date ASC",(like,like,like))
    else:
        cur.execute("SELECT * FROM flights ORDER BY date ASC")
    rows=[dict(r) for r in cur.fetchall()]; conn.close(); return rows

def _seed_users(conn):
    cur=conn.cursor(); cur.execute("SELECT COUNT(*) FROM users"); count=cur.fetchone()[0]
    if count==0:
        cur.execute("INSERT INTO users (username,password_hash) VALUES (?,?)", ("admin", _hash_password("admin123")))
        conn.commit()

def get_flight_by_number_date(flight_number:str, date:str):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT * FROM flights WHERE flight_number=? AND date=?",(flight_number,date))
    row=cur.fetchone(); conn.close(); return dict(row) if row else None

def seats_booked_for_flight(flight_number:str, date:str):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT COUNT(*) FROM reservations WHERE flight_number=? AND date=?",(flight_number,date))
    count=cur.fetchone()[0]; conn.close(); return int(count)

def _dedupe_reservations(conn):
    cur=conn.cursor()
    cur.execute("""
        DELETE FROM reservations
        WHERE id IN (
            SELECT r1.id FROM reservations r1
            JOIN (
                SELECT flight_number, date, seat_number, MIN(id) AS keep_id
                FROM reservations
                GROUP BY flight_number, date, seat_number
                HAVING COUNT(*) > 1
            ) g
            ON r1.flight_number=g.flight_number AND r1.date=g.date AND r1.seat_number=g.seat_number
            WHERE r1.id <> g.keep_id
        )
    """)
    conn.commit()

def reserved_seat_numbers(flight_number:str, date:str):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT seat_number FROM reservations WHERE flight_number=? AND date=?",(flight_number,date))
    seats=[str(r[0]) for r in cur.fetchall()]; conn.close(); return set(seats)

def reservations_exist_for_flight(flight_number:str, date:str):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT 1 FROM reservations WHERE flight_number=? AND date=? LIMIT 1",(flight_number,date))
    row=cur.fetchone(); conn.close(); return bool(row)

# CRUD for flights
def create_flight(data:dict):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("INSERT INTO flights (flight_number,departure,destination,date,price,total_seats) VALUES (:flight_number,:departure,:destination,:date,:price,:total_seats)",data)
    conn.commit(); fid=cur.lastrowid; conn.close(); return fid

def update_flight(fid:int,data:dict):
    conn=get_conn(); cur=conn.cursor(); data=dict(data); data['id']=fid
    cur.execute("UPDATE flights SET flight_number=:flight_number,departure=:departure,destination=:destination,date=:date,price=:price,total_seats=:total_seats WHERE id=:id",data)
    conn.commit(); conn.close()

def delete_flight(fid:int):
    conn=get_conn(); cur=conn.cursor()
    # Guard: do not allow delete if reservations exist
    cur.execute("SELECT flight_number,date FROM flights WHERE id=?",(fid,))
    row=cur.fetchone()
    if row:
        fn=row[0]; dt=row[1]
        cur.execute("SELECT 1 FROM reservations WHERE flight_number=? AND date=? LIMIT 1",(fn,dt))
        if cur.fetchone():
            conn.close(); raise Exception("Cannot delete a flight with existing reservations")
    cur.execute("DELETE FROM flights WHERE id=?",(fid,))
    conn.commit(); conn.close()

