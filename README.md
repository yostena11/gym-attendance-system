# Gym Attendance System

A production-ready Gym Attendance Management System built with Flask and PostgreSQL.

---

## Overview

The Gym Attendance System provides secure member management, attendance tracking, and branch administration for multi-branch gyms.

The project is designed using clean architecture principles and follows industry-standard software engineering practices.

---

## Features

### Authentication

- JWT Authentication
- Role-Based Access Control (RBAC)

### Branch Management

- Multi-branch support
- Branch-specific permissions

### User Management

- Admin
- Operation Manager
- Receptionist

### Member Management

- Registration
- Updates
- Status Management
- Branch Assignment

### Membership Renewal

- Membership Extension
- Immutable Renewal History

### Attendance

- QR Code Attendance
- Employee ID Attendance
- One Attendance Per Day
- Schedule Validation

---

## Technology Stack

Backend

- Python
- Flask

Database

- PostgreSQL

ORM

- SQLAlchemy

Authentication

- Flask-JWT-Extended

Migration

- Alembic
- Flask-Migrate

---

## Documentation

See the docs folder.

- Architecture
- Database
- Security
- API Standards
- Deployment
- Coding Standards

---

## Project Structure

app/

docs/

migrations/

tests/

requirements.txt

run.py

---

## Getting Started

Clone repository

Install dependencies

Configure environment variables

Run migrations

Start server

---

## Future Enhancements

- Dashboard
- Reports
- Audit Logs
- Docker
- CI/CD
- Monitoring

---

## License

MIT