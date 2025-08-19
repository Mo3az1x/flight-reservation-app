# Flight Reservation App (Tkinter + SQLite)

Modern desktop app to browse flights, book seats with pricing and availability, and manage reservations. Includes authentication and an admin panel.

## Features
- Authentication: Login/Sign Up (passwords hashed)
- Admin: Manage flights (price, total seats, dates)
- Booking: Suggested flights with prices and live available seats
- Seat safety: Unique seat per flight and date; auto-assigns seat if empty
- Reservations: Search, edit, delete (scoped to logged-in user)
- UI/UX: Full-screen layout, styled navbar, scrollable tables, Light/Dark theme

## Quick Start
```bash
python main.py
```

### Login
- Use the seeded admin account on first run:
  - username: `admin`
  - password: `admin123`
- Or click “Sign Up” to create a user and log in.

### Admin Panel
- Click “Admin” in the top bar to create/edit/delete flights.
- You cannot delete a flight that already has reservations.

## Database
- Location: `~/.skybooker/flights.db` (moved out of OneDrive to avoid sync locks)
- On first run, the app migrates the old `flights.db` (if found in the project folder) and seeds sample flights and the admin user.
- SQLite configuration uses WAL mode and a busy timeout to minimize lock errors on Windows.

## Troubleshooting
- “database is locked”: Close any external DB viewers and ensure OneDrive is not syncing the old project `flights.db`. The active DB is at `~/.skybooker/flights.db`.
- “Seat already booked”: The app enforces unique `(flight_number, date, seat_number)`. Choose another seat or a different flight/date.
- Reset DB: Close the app and delete `~/.skybooker/flights.db` (this removes all data). Re-run to re-seed flights and admin.


## Latest Updates (2025-08-19)
- Authentication added: Login/Sign Up pages with hashed passwords; seeded admin (`admin`/`admin123`).
- Flights catalog: Price and total seats; suggested flights list with search.
- Seat availability: Live available seats; unique seat constraint per flight/date with clear error messages.
- Admin panel: Create/Edit/Delete flights; prevents deleting flights that have reservations.
- UI/UX: Full-screen window, redesigned continuous navbar, scrollable tables, consistent padding, theme-aware styles.
- Database reliability: DB moved to `~/.skybooker/flights.db`, enabled WAL journaling and busy timeout, foreign keys on.
- Migration safety: Auto-deduplicate duplicate seat reservations before creating the unique index.
- Booking enhancements: Auto-assigns a seat number if left empty; price included in reservations list and edit.



## Screenshot
![App Screenshot](screenshot.png)
