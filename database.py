import os, sqlite3, hashlib, shutil
import binascii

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
        time TEXT NOT NULL,
        seat_number TEXT NOT NULL
    )""")
    # Add new columns if missing
    _ensure_column(cur,"reservations","price","REAL","0")
    _ensure_column(cur,"reservations","user_id","INTEGER","NULL")
    _ensure_column(cur,"reservations","time","TEXT","'00:00'")

    # users table
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )""")
    # store salt separately for stronger PBKDF2 hashing
    _ensure_column(cur, "users", "password_salt", "TEXT", "''")

    # flights table
    cur.execute("""CREATE TABLE IF NOT EXISTS flights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        flight_number TEXT NOT NULL,
        departure TEXT NOT NULL,
        destination TEXT NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL DEFAULT '09:00',
        price REAL NOT NULL,
        total_seats INTEGER NOT NULL,
        UNIQUE(flight_number,date,time)
    )""")
    # Migrate time column if missing
    _ensure_column(cur,"flights","time","TEXT","'09:00'")
    # Add flight class column if missing
    _ensure_column(cur,"flights","flight_class","TEXT","'Economy'")

    # seats table: one row per seat per flight
    cur.execute("""CREATE TABLE IF NOT EXISTS seats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        flight_id INTEGER NOT NULL,
        seat_number TEXT NOT NULL,
        class TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Available',
        UNIQUE(flight_id, seat_number),
        FOREIGN KEY(flight_id) REFERENCES flights(id) ON DELETE CASCADE
    )""")

    conn.commit()
    _seed_flights(conn)
    _seed_seats(conn)
    _seed_users(conn)
    # Add indexes/constraints
    cur = conn.cursor()
    # Deduplicate existing conflicting reservations prior to adding unique index
    _dedupe_reservations(conn)
    # Replace old unique index (without time) with time-aware one
    try:
        cur.execute("DROP INDEX IF EXISTS idx_res_unique_seat")
    except Exception:
        pass
    try:
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_res_unique_seat_v2 ON reservations(flight_number, date, time, seat_number)")
    except sqlite3.IntegrityError:
        _dedupe_reservations(conn)
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_res_unique_seat_v2 ON reservations(flight_number, date, time, seat_number)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_res_user ON reservations(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_flight_search ON flights(departure, destination, date, time)")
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
    if 'time' not in payload or not payload['time']:
        payload['time'] = '00:00'
    try:
        # Start transaction: ensure seat is still available, mark it booked, then insert reservation
        cur.execute("SELECT id FROM flights WHERE flight_number=? AND date=? AND time=?", (payload['flight_number'], payload['date'], payload['time']))
        row = cur.fetchone()
        if not row:
            raise Exception("Flight not found")
        flight_id = row[0]
        # Check seat exists and is Available
        cur.execute("SELECT status FROM seats WHERE flight_id=? AND seat_number=?", (flight_id, payload['seat_number']))
        s = cur.fetchone()
        if not s:
            raise Exception("Seat not found for this flight")
        if s[0] != 'Available':
            raise Exception("Seat already booked for this flight and date. Please choose another seat.")
        # mark seat booked
        cur.execute("UPDATE seats SET status='Booked' WHERE flight_id=? AND seat_number=?", (flight_id, payload['seat_number']))
        # insert reservation
        cur.execute("INSERT INTO reservations (name,flight_number,departure,destination,date,time,seat_number,price,user_id) VALUES (:name,:flight_number,:departure,:destination,:date,:time,:seat_number,:price,:user_id)",payload)
        conn.commit()
    except sqlite3.IntegrityError as e:
        conn.rollback()
        msg=str(e)
        if "idx_res_unique_seat" in msg or "UNIQUE" in msg:
            raise Exception("Seat already booked for this flight and date. Please choose another seat.")
        raise
    except Exception:
        conn.rollback(); raise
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

def _pbkdf2_hash(password: str, salt_hex: str) -> str:
    salt = binascii.unhexlify(salt_hex)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return binascii.hexlify(dk).decode("ascii")

def create_user(username:str,password:str):
    conn=get_conn(); cur=conn.cursor()
    try:
        salt = os.urandom(16)
        salt_hex = binascii.hexlify(salt).decode("ascii")
        pwd_hash = _pbkdf2_hash(password, salt_hex)
        cur.execute("INSERT INTO users (username,password_hash,password_salt) VALUES (?,?,?)",(username,pwd_hash,salt_hex))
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
    try:
        stored_hash = row["password_hash"]
        salt = row["password_salt"] or ""
        if not salt:
            # fallback to legacy sha256
            chk = hashlib.sha256(password.encode("utf-8")).hexdigest()
            ok = chk == stored_hash
        else:
            chk = _pbkdf2_hash(password, salt)
            ok = chk == stored_hash
        return dict(row) if ok else None
    except Exception:
        return None

# ---------------- Flights & Seats -----------------
def _seed_flights(conn):
    cur = conn.cursor()
    # the 20 flights to ensure exist in the DB (do not overwrite existing flights)
    sample = [
        ("SKY101","Cairo","Dubai","2025-09-01","08:00",300.0,50,"Economy"),
        ("SKY102","Dubai","London","2025-09-02","09:30",750.0,30,"Business"),
        ("SKY103","London","New York","2025-09-03","11:00",600.0,60,"Economy"),
        ("SKY104","Paris","Cairo","2025-09-04","14:00",250.0,40,"Economy"),
        ("SKY105","Berlin","Rome","2025-09-05","15:30",200.0,50,"Economy"),
        ("SKY106","Rome","Paris","2025-09-06","07:45",220.0,45,"Economy"),
        ("SKY107","Tokyo","Sydney","2025-09-07","12:00",1200.0,20,"First"),
        ("SKY108","Sydney","Tokyo","2025-09-08","19:00",800.0,50,"Economy"),
        ("SKY109","New York","Toronto","2025-09-09","10:00",180.0,60,"Economy"),
        ("SKY110","Toronto","New York","2025-09-09","20:00",180.0,60,"Economy"),
        ("SKY111","Cairo","Paris","2025-09-10","06:30",500.0,40,"Business"),
        ("SKY112","Paris","London","2025-09-11","08:15",150.0,50,"Economy"),
        ("SKY113","London","Berlin","2025-09-12","13:45",220.0,40,"Economy"),
        ("SKY114","Berlin","Cairo","2025-09-13","17:30",280.0,45,"Economy"),
        ("SKY115","Dubai","Sydney","2025-09-14","22:00",1000.0,25,"First"),
        ("SKY116","Sydney","Dubai","2025-09-15","05:00",950.0,30,"Business"),
        ("SKY117","Rome","Dubai","2025-09-16","16:00",400.0,50,"Economy"),
        ("SKY118","Tokyo","Cairo","2025-09-17","23:00",900.0,40,"Economy"),
        ("SKY119","Cairo","Berlin","2025-09-18","09:00",350.0,45,"Economy"),
        ("SKY120","Paris","Tokyo","2025-09-19","21:00",1100.0,20,"First"),
    ]
    # Insert only missing flights based on flight_number
    for fn, dep, dest, date, time, price, seats, fclass in sample:
        cur.execute("SELECT 1 FROM flights WHERE flight_number=?", (fn,))
        if cur.fetchone():
            # flight exists, skip
            continue
        cur.execute(
            "INSERT INTO flights (flight_number,departure,destination,date,time,price,total_seats,flight_class) VALUES (?,?,?,?,?,?,?,?)",
            (fn, dep, dest, date, time, price, seats, fclass),
        )
        conn.commit()
        fid = cur.lastrowid
        # create seats for newly inserted flight
        try:
            create_seats_for_flight(fid, seats, fclass)
        except Exception:
            # non-fatal: continue
            pass
    conn.commit()

def list_flights(filter_text=""):
    conn=get_conn(); cur=conn.cursor()
    if filter_text:
        like=f"%{filter_text}%"; cur.execute("SELECT * FROM flights WHERE flight_number LIKE ? OR departure LIKE ? OR destination LIKE ? ORDER BY date ASC, time ASC",(like,like,like))
    else:
        cur.execute("SELECT * FROM flights ORDER BY date ASC, time ASC")
    rows=[dict(r) for r in cur.fetchall()]; conn.close(); return rows

def _seed_users(conn):
    cur=conn.cursor(); cur.execute("SELECT COUNT(*) FROM users"); count=cur.fetchone()[0]
    if count==0:
        # create default admin with secure hashed password
        salt = os.urandom(16); salt_hex = binascii.hexlify(salt).decode('ascii')
        admin_hash = _pbkdf2_hash("admin123", salt_hex)
        cur.execute("INSERT INTO users (username,password_hash,password_salt) VALUES (?,?,?)", ("admin", admin_hash, salt_hex))
        conn.commit()

def create_seats_for_flight(flight_id: int, total_seats: int, seat_class: str = "Economy"):
    conn = get_conn(); cur = conn.cursor()
    # if seats already exist for this flight, skip
    cur.execute("SELECT COUNT(*) FROM seats WHERE flight_id=?", (flight_id,))
    if cur.fetchone()[0] > 0:
        conn.close(); return
    # simple numbering 1..N
    to_insert = []
    for i in range(1, int(total_seats) + 1):
        to_insert.append((flight_id, str(i), seat_class, 'Available'))
    cur.executemany("INSERT INTO seats (flight_id,seat_number,class,status) VALUES (?,?,?,?)", to_insert)
    conn.commit(); conn.close()

def _seed_seats(conn):
    cur = conn.cursor()
    cur.execute("SELECT id,total_seats,flight_class FROM flights")
    rows = cur.fetchall()
    for r in rows:
        fid = r[0]; total = r[1]; fclass = r[2] if len(r) > 2 else 'Economy'
        # create seats only if none exist for this flight
        cur2 = conn.cursor(); cur2.execute("SELECT COUNT(*) FROM seats WHERE flight_id=?", (fid,))
        if cur2.fetchone()[0] == 0:
            to_insert = [(fid, str(i), fclass, 'Available') for i in range(1, int(total) + 1)]
            cur2.executemany("INSERT INTO seats (flight_id,seat_number,class,status) VALUES (?,?,?,?)", to_insert)
            conn.commit()

def get_flight_by_number_date(flight_number:str, date:str, time:str=None):
    conn=get_conn(); cur=conn.cursor()
    if time is None:
        cur.execute("SELECT * FROM flights WHERE flight_number=? AND date=?",(flight_number,date))
    else:
        cur.execute("SELECT * FROM flights WHERE flight_number=? AND date=? AND time=?",(flight_number,date,time))
    row=cur.fetchone(); conn.close(); return dict(row) if row else None

def seats_booked_for_flight(flight_number:str, date:str, time:str=None):
    conn=get_conn(); cur=conn.cursor()
    if time is None:
        cur.execute("SELECT COUNT(*) FROM reservations WHERE flight_number=? AND date=?",(flight_number,date))
    else:
        cur.execute("SELECT COUNT(*) FROM reservations WHERE flight_number=? AND date=? AND time=?",(flight_number,date,time))
    count=cur.fetchone()[0]; conn.close(); return int(count)

def available_seats_for_flight(flight_number:str, date:str, time:str):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT total_seats FROM flights WHERE flight_number=? AND date=? AND time=?",(flight_number,date,time))
    row=cur.fetchone()
    total=int(row[0]) if row else 0
    booked=seats_booked_for_flight(flight_number,date,time)
    conn.close(); return max(0,total-booked)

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

def reserved_seat_numbers(flight_number:str, date:str, time:str=None):
    conn=get_conn(); cur=conn.cursor()
    if time is None:
        cur.execute("SELECT seat_number FROM reservations WHERE flight_number=? AND date=?",(flight_number,date))
    else:
        cur.execute("SELECT seat_number FROM reservations WHERE flight_number=? AND date=? AND time=?",(flight_number,date,time))
    seats=[str(r[0]) for r in cur.fetchall()]; conn.close(); return set(seats)

def reservations_exist_for_flight(flight_number:str, date:str, time:str=None):
    conn=get_conn(); cur=conn.cursor()
    if time is None:
        cur.execute("SELECT 1 FROM reservations WHERE flight_number=? AND date=? LIMIT 1",(flight_number,date))
    else:
        cur.execute("SELECT 1 FROM reservations WHERE flight_number=? AND date=? AND time=? LIMIT 1",(flight_number,date,time))
    row=cur.fetchone(); conn.close(); return bool(row)

# CRUD for flights
def create_flight(data:dict):
    conn=get_conn(); cur=conn.cursor()
    data=dict(data)
    if 'time' not in data or not data['time']:
        data['time']='09:00'
    if 'flight_class' not in data or not data['flight_class']:
        data['flight_class']='Economy'
    cur.execute("INSERT INTO flights (flight_number,departure,destination,date,time,price,total_seats,flight_class) VALUES (:flight_number,:departure,:destination,:date,:time,:price,:total_seats,:flight_class)",data)
    conn.commit(); fid=cur.lastrowid
    try:
        # create seats for the new flight
        create_seats_for_flight(fid, data.get('total_seats', 0), data.get('flight_class', 'Economy'))
    except Exception:
        pass
    conn.close(); return fid

def update_flight(fid:int,data:dict):
    conn=get_conn(); cur=conn.cursor(); data=dict(data); data['id']=fid
    if 'time' not in data or not data['time']:
        # keep existing time
        cur.execute("SELECT time FROM flights WHERE id=?",(fid,)); row=cur.fetchone(); data['time']=row[0] if row else '09:00'
    if 'flight_class' not in data or not data['flight_class']:
        try:
            cur.execute("SELECT flight_class FROM flights WHERE id=?",(fid,)); r=cur.fetchone(); data['flight_class']=r[0] if r else 'Economy'
        except Exception:
            data['flight_class']='Economy'
    cur.execute("UPDATE flights SET flight_number=:flight_number,departure=:departure,destination=:destination,date=:date,time=:time,price=:price,total_seats=:total_seats,flight_class=:flight_class WHERE id=:id",data)
    conn.commit()
    try:
        # ensure seats exist / recreate if needed
        create_seats_for_flight(fid, data.get('total_seats', 0), data.get('flight_class', 'Economy'))
    except Exception:
        pass
    conn.close()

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

