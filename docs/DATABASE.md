# Gym Attendance System
## Database Design Document

Version: 1.0
Status: Database Freeze
Last Updated: 2026-07-18

---

# 1. Purpose

This document defines the database architecture of the Gym Attendance System.

It serves as the single source of truth for:

- Database schema
- Table relationships
- Constraints
- Indexing strategy
- Referential integrity
- Business rules
- Future database evolution

All database modifications must be reflected in this document.

---

# 2. Database Technology

Database Engine

- PostgreSQL

ORM

- SQLAlchemy

Migration Tool

- Alembic (Flask-Migrate)

Timestamp Standard

- UTC

Application Time Zone

- Africa/Addis_Ababa

---

# 3. Entity Relationship Diagram

                    Branch
                       │
        ┌──────────────┼──────────────┐
        │              │              │
      Users         Members      AttendanceSchedule
                        │
          ┌─────────────┴─────────────┐
          │                           │
     Attendance            MembershipRenewal
          │
          └────────────── Created By ──────────────► User

Future Tables

Branch
    │
MemberBranchHistory

User
    │
AuditLog

AttendanceSchedule
    │
AttendanceSession (Future)

---

# 4. Table Summary

| Table | Purpose |
|--------|---------|
| branches | Gym branch information |
| users | System users |
| members | Gym members |
| attendances | Daily attendance records |
| attendance_schedules | Attendance schedule configuration |
| membership_renewals | Membership renewal history |

---

# 5. Table Documentation

## Branch

Purpose

Represents a physical gym branch.

Primary Key

id

Important Constraints

- branch_code is unique
- Branch names are not unique
- Branch deletion is restricted if referenced

Relationships

One Branch

- has many Users
- has many Members
- has many Attendances
- has one AttendanceSchedule

---

## User

Purpose

Represents authenticated staff members.

Roles

- Admin
- Operation Manager
- Receptionist

Relationships

One User

- belongs to one Branch
- records many Attendances
- performs many Membership Renewals

Security

Passwords are stored as hashes only.

---

## Member

Purpose

Represents a gym member.

Identifiers

- member_code
- employee_id
- qr_identifier

Relationships

One Member

- belongs to one Branch
- has many Attendances
- has many Membership Renewals

Business Rules

- Members are never physically deleted.
- Membership status controls attendance eligibility.
- QR identifiers must be unique.

---

## Attendance

Purpose

Stores one attendance record per member per day.

Business Rules

- One attendance per day.
- Attendance allowed only during active schedule.
- Attendance recorded by QR or Employee ID.
- Attendance belongs to exactly one Branch.

Unique Constraint

(member_id, attendance_date)

Indexes

- member_id
- attendance_date
- branch_id
- created_by

---

## AttendanceSchedule

Purpose

Defines the attendance schedule for each branch.

Current Design

One schedule per branch.

Future Enhancement

Support multiple attendance sessions per day without changing the attendance model.

Business Rules

- Schedule determines whether attendance is currently open.
- Sunday may have fewer sessions.
- Attendance outside active sessions is rejected.

---

## MembershipRenewal

Purpose

Stores an immutable history of membership renewals.

Business Rules

- Append-only.
- No update operations.
- No delete operations.

Relationships

Many renewals belong to one Member.

Each renewal records the User who performed it.

---

# 6. Referential Integrity

Foreign keys use RESTRICT by default.

CASCADE is avoided for historical records.

Historical data must never be removed unintentionally.

---

# 7. Index Strategy

Indexed Columns

branches.branch_code

users.username

users.branch_id

members.member_code

members.employee_id

members.qr_identifier

members.branch_id

attendances.member_id

attendances.branch_id

attendances.created_by

attendances.attendance_date

membership_renewals.member_id

membership_renewals.renewed_by

membership_renewals.created_at

Indexes are created to support frequent search and reporting operations.

---

# 8. Naming Standards

Tables

Plural nouns.

Examples

users

members

attendances

Columns

snake_case

Primary Keys

id

Foreign Keys

<entity>_id

Examples

member_id

branch_id

created_by

Timestamp Columns

created_at

updated_at

---

# 9. Data Lifecycle

Branch

Never physically deleted while referenced.

User

Soft deactivation using is_active.

Member

Never physically deleted.

Attendance

Immutable.

Membership Renewal

Append-only.

---

# 10. Future Database Roadmap

The following tables are planned but intentionally excluded from Version 1.0.

## AuditLog

Purpose

Track sensitive system actions.

Examples

- Login
- Password reset
- Branch transfer
- Member update
- User creation

---

## MemberBranchHistory

Purpose

Maintain complete branch transfer history.

---

## AttendanceSession

Purpose

Support multiple attendance sessions per day.

---

# 11. Database Design Principles

The database follows these principles:

DB-01: Data integrity is enforced by the database.

DB-02: Historical records are immutable.

DB-03: Business rules are implemented in the service layer.

DB-04: Foreign key constraints protect referential integrity.

DB-05: Indexes support operational and reporting workloads.

DB-06: UTC is the canonical storage time.

DB-07: All timestamps are timezone-aware.

DB-08: Members are never physically deleted.

DB-09: Attendance is immutable.

DB-10: Database schema changes require migration scripts and documentation updates.