# Event Ticket Booking & Management Platform

A RESTful API for an Event Ticket Booking & Management System built with FastAPI, SQLAlchemy, and PostgreSQL.

## Features

- **Customer**: Browse events, book tickets, manage bookings
- **Event Organizer**: Create and manage events
- **Admin**: Monitor revenue, bookings, and manage users

## Technology Stack

- **FastAPI** – High-performance async web framework
- **SQLAlchemy** – Async ORM with PostgreSQL
- **PostgreSQL** – Primary database
- **JWT Authentication** – Secure token-based auth
- **Docker & Docker Compose** – Containerized deployment
- **DB-based Seat Locking** – Row-level locking with `SELECT ... FOR UPDATE`

## Project Structure

```
ticket-booking-api/
├── app/
│   ├── main.py                    # Application entry point
│   ├── core/                      # Config, DB, security, dependencies
│   ├── models/                    # SQLAlchemy ORM models
│   ├── schemas/                   # Pydantic request/response models
│   ├── repositories/              # Data access layer
│   ├── services/                  # Business logic layer
│   ├── api/routes/                # API endpoints
│   ├── middleware/                # CORS, logging, rate limiter
│   ├── exceptions/                # Custom exceptions & handlers
│   └── utils/                     # Constants & validators
├── alembic/                       # Database migrations
├── tests/                         # Integration tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

## Quick Start

### Docker (Recommended)

```bash
# Build and start all services
docker compose up --build

# Access API documentation
open http://localhost:8000/docs
```

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env

# Run the application
uvicorn app.main:app --reload
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register customer/organizer |
| POST | `/auth/login` | Login and get JWT token |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get current user profile |
| PUT | `/users/me` | Update current user profile |

### Events
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/events/` | Create event (Organizer) |
| GET | `/events/` | List all events |
| GET | `/events/{id}` | Get event details |
| PUT | `/events/{id}` | Update event (Organizer) |
| DELETE | `/events/{id}` | Delete event (Organizer) |

### Seats
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/events/{id}/seats` | List seats for an event |
| POST | `/events/{id}/seats/lock` | Lock seats for booking |

### Bookings
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/bookings/` | Create a booking |
| GET | `/bookings/` | List user's bookings |
| GET | `/bookings/{id}` | Get booking details |
| PUT | `/bookings/{id}/confirm` | Confirm after payment |
| DELETE | `/bookings/{id}` | Cancel booking |

### Payments
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/payments/` | Process payment |
| GET | `/payments/{id}` | Get payment details |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/reports` | Revenue & booking reports |
| GET | `/admin/users` | List all users |
| DELETE | `/admin/users/{id}` | Delete a user |

## Booking Workflow

1. **Browse Events** → `GET /events/`
2. **View Seats** → `GET /events/{id}/seats`
3. **Create Booking** → `POST /bookings/` (locks seats, status: `pending`)
4. **Make Payment** → `POST /payments/`
5. **Confirm Booking** → `PUT /bookings/{id}/confirm` (seats become `booked`)

## Running Tests

```bash
# Run tests inside Docker
docker compose run --rm app pytest tests/ -v

# Run tests locally
pytest tests/ -v
```

## Database Tables

- **users** – Customers, Organizers, Admins
- **events** – Event details with seat counts
- **seats** – Individual seats with lock status
- **bookings** – Booking records with status
- **booking_seats** – Many-to-many booking ↔ seat mapping
- **payments** – Payment records

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Async PostgreSQL connection | `postgresql+asyncpg://...` |
| `JWT_SECRET_KEY` | Secret key for JWT tokens | (change in production) |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry | `60` |
| `SEAT_LOCK_TIMEOUT_SECONDS` | Seat lock duration | `300` |
