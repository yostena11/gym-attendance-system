# Gym Attendance System
## Software Architecture Document

Version: 1.0
Status: Draft (Architecture Freeze)
Last Updated: 2026-07-18

---

# 1. Purpose

The Gym Attendance System is a RESTful backend application designed to manage gym operations across multiple branches.

The system provides secure authentication, member management, attendance tracking, membership renewals, reporting, and administrative tools while maintaining data integrity, auditability, and scalability.

The primary objective is to build a production-ready backend that follows clean architecture principles without unnecessary complexity.

---

# 2. Technology Stack

Backend
- Python
- Flask

Database
- PostgreSQL

ORM
- SQLAlchemy

Authentication
- JWT (Flask-JWT-Extended)

Database Migration
- Flask-Migrate (Alembic)

Version Control
- Git

Future Infrastructure
- Docker
- Gunicorn
- Nginx
- GitHub Actions / GitLab CI
- Prometheus
- Grafana

---

# 3. Architectural Style

The project follows a layered architecture.

Client

↓

REST API

↓

Blueprint

↓

Route

↓

Service

↓

Model

↓

PostgreSQL

Responsibilities

Blueprint
- Groups endpoints by business domain.

Route
- Receives requests.
- Performs lightweight validation.
- Calls services.
- Returns API responses.

Service
- Implements business rules.
- Handles authorization checks.
- Performs database operations.
- Controls transactions.

Model
- Defines database schema.
- Defines relationships.
- Defines constraints.

Database
- Stores application data.
- Enforces relational integrity.

---

# 4. Project Structure

app/

blueprints/
    auth/
    users/
    members/
    branches/
    attendance/

models/

utils/

extensions.py

config.py

Future

core/
    responses.py
    errors.py
    logging.py

docs/

tests/

---

# 5. Design Principles

The project follows these principles.

## Single Responsibility

Every module has one responsibility.

Examples

Member Service

Responsible only for member operations.

Attendance Service

Responsible only for attendance operations.

Dashboard Service

Responsible only for dashboard statistics.

---

## Thin Routes

Rule A-01: Routes MUST NOT contain business logic.

Allowed

- Read request
- Call service
- Return response

Not allowed

- Database queries
- Permission logic
- Complex validation

---

## Business Logic

All business rules belong inside services.

Examples

- Renew membership
- Suspend member
- Record attendance
- Generate dashboard statistics

---

## Database Rules

Models define

- Tables
- Relationships
- Constraints
- Indexes

Business logic should not be implemented inside models.

---

# 6. Authorization

Authentication

JWT

Authorization

Role-Based Access Control (RBAC)

Roles

Admin

Operation Manager

Receptionist

Authorization decisions must be centralized and reusable.

---

# 7. API Design

RESTful endpoints.

Example

/api/v1/members

/api/v1/users

/api/v1/attendance

Collections support

- Pagination
- Filtering
- Sorting
- Search

---

# 8. API Response Standard

Success

{
    "success": true,
    "message": "...",
    "data": {}
}

Error

{
    "success": false,
    "message": "...",
    "errors": {}
}

Paginated

{
    "success": true,
    "data": [],
    "pagination": {
        "page": 1,
        "per_page": 20,
        "total": 100,
        "pages": 5
    }
}

---

# 9. Business Rules

General

Members are never physically deleted.

Attendance records are immutable.

Renewal history is append-only.

Branch transfers affect future attendance only.

Duplicate attendance for the same day is prohibited.

QR codes identify members by member_code only.

---

# 10. Time Handling

Database

UTC timestamps.

Application

Africa/Addis_Ababa timezone.

API

ISO-8601 format.

All datetime values must be timezone-aware.

---

# 11. Error Handling

Application errors return JSON.

No HTML responses.

HTTP status codes follow REST conventions.

---

# 12. Logging

Application logging uses Python logging.

print() must never be used in production code.

Future logging

INFO

WARNING

ERROR

CRITICAL

---

# 13. Database Philosophy

Database integrity is enforced through

Primary Keys

Foreign Keys

Unique Constraints

Indexes

Transactions

Application logic should never rely solely on frontend validation.

---

# 14. Security Principles

Passwords are hashed.

JWT authentication.

Role-based authorization.

Secrets stored in environment variables.

No sensitive information inside QR codes.

---

# 15. Performance Principles

Pagination for all collection endpoints.

Indexes on frequently searched columns.

Avoid N+1 queries.

Transactions where required.

---

# 16. Deployment Target

Production deployment

Internet

↓

Nginx

↓

Gunicorn

↓

Flask

↓

PostgreSQL

Monitoring

Prometheus

Grafana

Containerization

Docker

---

# 17. Future Enhancements

Dashboard

Audit Logs

Reports

Notifications

Mobile API

Public API

CI/CD

Automated Testing

---

# 18. Engineering Checklist

Every feature must satisfy

✓ Business rules documented

✓ Authorization reviewed

✓ Database impact reviewed

✓ API documented

✓ Tested in Postman

✓ Documentation updated

✓ Git committed

Only then is a feature considered complete.