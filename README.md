# Flight Reservation App (Tkinter + SQLite)

Lightweight desktop app to browse flights, book seats, and manage reservations. Built with Tkinter (ttk) and SQLite.

## Quick overview

- Authentication: Login / Sign up (passwords stored with PBKDF2+salt).
- Admin panel: create, edit, delete flights (can't delete flights with reservations).
- Booking: select flight/class/seat, price shown, reservations stored with seat-level uniqueness.
- UI: Responsive two-column booking layout, search/filter for flights, Light/Dark theme toggle (top-right).

## Quick start (Windows PowerShell)

Open PowerShell in the project folder and run:

```powershell
python main.py
```

Notes:

- Default admin account (seeded on first run): username `admin`, password `admin123`.
- The app stores the database at `%USERPROFILE%/.skybooker/flights.db` (moved out of OneDrive to avoid sync locks).

## Seeded flights

On initialization the app ensures a set of flights exist and will add missing ones (it will not overwrite or delete existing records). The seeded flight numbers include SKY101..SKY120 (example routes/dates: Cairo→Dubai 2025-09-01 08:00, Dubai→London 2025-09-02 09:30, ...). These appear in the Booking page's "Available Flights" list when present in the DB.

If you already have a populated DB and want to add the seed flights, either delete `%USERPROFILE%/.skybooker/flights.db` to re-seed or run the provided helper (see `scripts/` if present).

## Database

- Location: `%USERPROFILE%/.skybooker/flights.db`.
- Uses WAL journaling and a busy timeout to reduce lock contention on Windows.
- Schema includes `users`, `flights`, `seats`, `reservations`. Seats are created per flight and tracked by status (`Available` / `Booked`).

## Troubleshooting

- `database is locked`: Close DB viewers and ensure the old project `flights.db` (in OneDrive) is not being used. Use the app's DB at `%USERPROFILE%/.skybooker/flights.db`.
- `Seat already booked`: The app enforces a unique seat per flight/date/time — pick another seat or flight/time.
- Reset DB (destructive): Close the app and delete `%USERPROFILE%/.skybooker/flights.db`. Restart to re-seed.

## Notes for pushing

- Ensure your working tree only contains intended changes before committing.
- Recommended commit message: "Add seeded flights and DB seeding improvements; README update"

## Screenshot

![App Screenshot](screenshot.png)

---

If you want, I can also add a simple `scripts/show_flights.py` that prints the current flights (idempotent) so you can verify the SKY101..SKY120 rows before committing.
