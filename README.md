# GoHomeTour — Bus Ticket Booking & Fleet Management Web App

A role-based bus ticket booking and operations web application built with **Python** and **FastHTML (HTMX)** using Object-Oriented Programming principles. Supports **Guest/Member** booking with QR code tickets, **Driver** QR ticket verification, and **Manager** route/schedule/fleet assignment.

## Key Features by Role

### Guest & Member
- **Search & Browse Routes:** Filter trips by origin, destination, and travel date dynamically with HTMX.
- **Registration & Login:** Account creation and role-based login routing (`Member`, `Driver`, `Manager`).
- **Booking Flow:** Select 1–4 passengers, pick available seats, calculate fare (180 THB/ticket), and view the payment summary.
- **Manage Bookings & QR E-Tickets:** Generates QR code tickets (`qrcode`), with support for postponing trips, updating passenger info, canceling tickets, and viewing used/invalid ticket history.

### Driver
- **Assigned Trips:** View upcoming routes and schedules assigned by the manager.
- **QR Ticket Verification:** Upload a passenger's QR ticket image to decode (`pyzbar` + `Pillow`) and mark valid tickets as used.
- **Availability Status:** Toggle working status (`Available` / `Unavailable`).

### Manager
- **Routes & Schedules:** Create new routes from ordered stations and define 4-hour departure schedules.
- **Trips & Dispatch:** Create scheduled trips with available buses and assign available drivers without time conflicts.
- **Operations Overview:** Monitor active trips and driver statuses.

## OOP Architecture (`Back_end.py`)
- **Core Coordinator:** `System` manages users, buses, stations, routes, schedules, and trips.
- **User Hierarchy (Inheritance):** Base class `User` extended by `Member`, `Manager`, and `Driver`.
- **Seat Hierarchy (Inheritance):** Base class `Seats` extended by `TravellingSeats` (adds availability status per trip).
- **Booking Domain:** `Booking` aggregates `Ticket` and `PassengerInfo` objects; `Travelling` links `Bus`, `Schedule`, `Route`, `Station`, and `Driver`.

## Demo Accounts (Seeded In-Memory Data)
| Role | Email | Password |
| :--- | :--- | :--- |
| Member | `doe@example.com` | `123` |
| Driver | `cena@example.com` | `789` |
| Manager | `admin@example.com` | `321` |

## Tech Stack
- **Language:** Python
- **Web Framework:** FastHTML (with HTMX dynamic updates)
- **QR Processing:** `qrcode`, `pyzbar`, `Pillow`
- **Documentation:** `GoHomeTour_Report.pdf` (Use Case, Class & Sequence Diagrams)

## Getting Started
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: `pyzbar` requires the system `zbar` shared library on some Linux/macOS environments.)*
2. Run the web application:
   ```bash
   python Front_end.py
   ```
3. Open the local URL printed in the terminal (default FastHTML port is usually `5001`).

## Known Limitations
- Data is stored in memory and resets whenever the server restarts (no persistent database).
- Built as a Year 1 coursework prototype: demo credentials use plaintext storage and global session variables, so it is intended for local demonstration rather than production deployment.

---
*Note: Developed as a collaborative team project (4 members) for Object-Oriented Programming at King Mongkut's Institute of Technology Ladkrabang (KMITL), Semester 2 / 2024.*
