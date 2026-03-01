# 🎫 Ticket Booking System — Microservices Architecture

A fully functional **Event Ticket Booking & Management Platform** built with **FastAPI**, **SQLAlchemy**, **PostgreSQL**, **JWT**, and **Docker**, refactored into a proper **microservice architecture** with an **API Gateway**.

---

## 🏗️ Architecture

```
                    ┌─────────────────────┐
                    │   API Gateway :8000  │
                    └──────┬──────┬───────┘
                           │      │
              ┌────────────┤      ├────────────┐
              ▼            ▼      ▼            ▼
  ┌───────────────┐ ┌──────────────┐ ┌────────────────┐
  │ Auth Service  │ │Event Service │ │Booking Service │
  │    :8001      │ │   :8002      │ │    :8003       │
  └───────┬───────┘ └──────┬───────┘ └───────┬────────┘
          │                │                 │
          └────────────────┼─────────────────┘
                           ▼
                  ┌──────────────────┐
                  │  PostgreSQL DB   │
                  │   :5433          │
                  └──────────────────┘
```

## 📦 Services

| Service | Port | Description |
|---------|------|-------------|
| **API Gateway** | 8000 | Routes all traffic to downstream services |
| **Auth Service** | 8001 | Registration, login, JWT authentication, user management |
| **Event Service** | 8002 | Event CRUD, seat listing, seat locking |
| **Booking Service** | 8003 | Booking management, payments, admin reports |

## 🔀 API Gateway Routing

| URL Prefix | Target Service |
|------------|----------------|
| `/auth/*` | Auth Service (8001) |
| `/users/*` | Auth Service (8001) |
| `/events/*` | Event Service (8002) |
| `/bookings/*` | Booking Service (8003) |
| `/payments/*` | Booking Service (8003) |
| `/admin/*` | Booking Service (8003) |

## 📁 Project Structure

```
Ticket_Booking_Microservices/
├── docker-compose.yml
├── .dockerignore
├── README.md
├── api_gateway/
│   ├── Dockerfile
│   └── app/
│       ├── main.py
│       ├── requirements.txt
│       └── middleware/
├── auth_service/
│   ├── .env
│   ├── Dockerfile
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   └── test_users.py
│   └── app/
│       ├── main.py
│       ├── requirements.txt
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── repositories/
│       ├── routers/
│       ├── schemas/
│       ├── services/
│       ├── exceptions/
│       ├── middleware/
│       └── utils/
├── event_service/
│   ├── .env
│   ├── Dockerfile
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_events.py
│   │   └── test_seats.py
│   └── app/
│       └── (same structure as auth_service)
└── booking_service/
    ├── .env
    ├── Dockerfile
    ├── tests/
    │   ├── conftest.py
    │   ├── test_bookings.py
    │   ├── test_payments.py
    │   └── test_admin.py
    └── app/
        └── (same structure as auth_service)
```

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose

### Run All Services
```bash
docker-compose up --build -d
```

### Health Check
```bash
# Gateway health
curl http://localhost:8000/

# All services health
curl http://localhost:8000/health/services
```

## 📋 API Endpoints

### Auth Service (`/auth`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and get JWT token |

### User Service (`/users`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get current user profile |
| PUT | `/users/me` | Update current user profile |
| GET | `/users/` | List all users (admin only) |
| DELETE | `/users/{id}` | Delete a user (admin only) |

### Event Service (`/events`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/events/` | Create event (organizer only) |
| GET | `/events/` | List all events |
| GET | `/events/{id}` | Get event by ID |
| PUT | `/events/{id}` | Update event (organizer only) |
| DELETE | `/events/{id}` | Delete event (organizer only) |
| GET | `/events/{id}/seats` | List seats for an event |
| POST | `/events/{id}/seats/lock` | Lock seats for booking |

### Booking Service (`/bookings`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/bookings/` | Create a booking |
| GET | `/bookings/` | List user's bookings |
| GET | `/bookings/{id}` | Get booking by ID |
| PUT | `/bookings/{id}/confirm` | Confirm a booking |
| DELETE | `/bookings/{id}` | Cancel a booking |

### Payment Service (`/payments`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/payments/` | Create a payment |
| GET | `/payments/{id}` | Get payment by ID |

### Admin (`/admin`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/reports` | Get platform reports (admin only) |

## ✅ Test Results — 16 Key Test Cases

| # | Service | Test Case | Status |
|---|---------|-----------|--------|
| 1 | Auth | `test_register_user` — Register a new customer | ✅ PASSED |
| 2 | Auth | `test_register_duplicate_email` — Reject duplicate registration | ✅ PASSED |
| 3 | Auth | `test_login_success` — Login with valid credentials | ✅ PASSED |
| 4 | Auth | `test_login_wrong_password` — Reject invalid password | ✅ PASSED |
| 5 | Auth | `test_get_current_user_profile` — Get logged-in user profile | ✅ PASSED |
| 6 | Auth | `test_customer_cannot_list_users` — RBAC blocks customer from admin route | ✅ PASSED |
| 7 | Event | `test_create_event` — Organizer creates an event with seats | ✅ PASSED |
| 8 | Event | `test_customer_cannot_create_event` — RBAC blocks customer from creating events | ✅ PASSED |
| 9 | Event | `test_list_events` — List all available events | ✅ PASSED |
| 10 | Event | `test_delete_event` — Delete event and verify removal | ✅ PASSED |
| 11 | Event | `test_lock_seats` — Lock seats for booking | ✅ PASSED |
| 12 | Booking | `test_create_booking` — Create a booking with seat selection | ✅ PASSED |
| 13 | Booking | `test_confirm_booking` — Confirm a pending booking | ✅ PASSED |
| 14 | Booking | `test_cancel_booking` — Cancel a booking and release seats | ✅ PASSED |
| 15 | Booking | `test_create_payment` — Process payment for a booking | ✅ PASSED |
| 16 | Booking | `test_admin_reports` — Admin gets platform-wide reports | ✅ PASSED |

> **Total: 46/46 tests passed across all services**

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **ORM**: SQLAlchemy (async)
- **Database**: PostgreSQL
- **Auth**: JWT (python-jose)
- **Containerization**: Docker & Docker Compose
- **Testing**: pytest + pytest-asyncio + httpx

## 🔐 Roles

| Role | Permissions |
|------|-------------|
| **Customer** | Register, login, book tickets, make payments |
| **Organizer** | All customer permissions + create/manage events |
| **Admin** | All permissions + user management + platform reports |
