# Gym Attendance System

## Stack

Backend:
- Flask
- SQLAlchemy
- PostgreSQL
- Flask JWT Extended

## Architecture

app/
 ├── models
 ├── blueprints
 │    ├── users
 │    ├── members
 │    ├── attendance
 │
 ├── services
 ├── utils

## Completed Features

✅ Authentication
✅ JWT Authorization
✅ User Management
✅ Branch Management
✅ Member Management
✅ Membership Renewal
✅ Membership Renewal History


## Current Goal

Complete remaining backend MVP:

1. Attendance
2. Dashboard
3. Search
4. QR Code
5. Audit Logs


## Rules

- Keep routes thin.
- Business logic belongs in services.
- Do not break existing APIs.
- Always create migrations.
- Follow existing response format.