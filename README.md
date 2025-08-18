# Simple Flight Reservation (Tkinter + SQLite)

A basic desktop app to **book, view, update, and delete** flight reservations, following the attached project specification.

## Tech
- Python 3.8+
- Tkinter (GUI, comes with Python)
- SQLite (built-in)
- GitHub (version control)

## Database Schema (`flights.db`)
Table: `reservations`
- `id` (INTEGER, PK, AUTOINCREMENT)
- `name` (TEXT) — Passenger Name
- `flight_number` (TEXT)
- `departure` (TEXT)
- `destination` (TEXT)
- `date` (TEXT, YYYY-MM-DD)
- `seat_number` (TEXT)

## Run Locally
```bash
python main.py
```

## File Structure
```
/flight_reservation_app_att
  ├── main.py              # App entry
  ├── database.py          # SQLite setup and CRUD
  ├── home.py              # Home page
  ├── booking.py           # Booking form
  ├── reservations.py      # List / search / delete / open edit
  ├── edit_reservation.py  # Edit selected reservation
  ├── flights.db           # Auto-created on first run
  ├── requirements.txt     # Notes (uses stdlib)
  ├── README.md            # Documentation
  └── .gitignore
```

## Build Windows EXE (PyInstaller)
```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name main main.py
```
The executable appears in `dist/main.exe`.

> Tip: If you want a custom icon, add `--icon icon.ico` (place `icon.ico` beside `main.py`).

## Upload to GitHub
```bash
git init
git add .
git commit -m "Initial commit: Tkinter + SQLite flight reservation app"
git branch -M main
git remote add origin https://github.com/<your-username>/flight-reservation-tkinter
git push -u origin main
```

## Notes
- Minimal validation is included (required fields + date format).
- All dependencies are from Python stdlib, so `requirements.txt` is informational.
