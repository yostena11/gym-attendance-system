# Gym Attendance System
# Coding Standards

Version: 1.0
Status: Active Standard
Last Updated: 2026-07-18

---

# 1. Purpose

This document defines the coding standards for the Gym Attendance System.

The goal is to ensure consistency, maintainability, readability, and scalability throughout the project.

All contributors must follow these standards.

---

# 2. General Principles

The project follows the following principles:

- Simplicity over cleverness.
- Readability over brevity.
- Explicit is better than implicit.
- Business logic belongs in services.
- One responsibility per module.
- Code should be easy to test.

---

# 3. Project Structure

The application follows a layered architecture.

Client

↓

Blueprint

↓

Route

↓

Service

↓

Model

↓

Database

Each layer has a single responsibility.

---

# 4. Naming Conventions

## Classes

PascalCase

Example

MemberService

AttendanceSchedule

MembershipRenewal

---

## Functions

snake_case

Examples

create_member()

renew_membership()

record_attendance()

---

## Variables

snake_case

Examples

member_id

branch_code

attendance_date

---

## Constants

UPPER_CASE

Examples

DEFAULT_PAGE_SIZE

MAX_PAGE_SIZE

DEFAULT_TIMEZONE

---

## Files

snake_case.py

Examples

member.py

attendance_schedule.py

membership_renewal.py

---

# 5. Routes

Routes MUST

Receive requests

Call services

Return responses

Routes MUST NOT

Contain business logic

Query the database

Perform authorization decisions

Duplicate validation logic

---

# 6. Services

Services contain

Business rules

Transactions

Authorization checks

Database operations

Every service should perform one business operation.

---

# 7. Models

Models define

Database schema

Relationships

Constraints

Indexes

Models MUST NOT

Contain business workflows

Perform HTTP operations

Call external services

---

# 8. Validation

Validation should occur before business logic executes.

Validation includes

Required fields

Data types

Length

Business rules

Enums

---

# 9. Error Handling

Raise meaningful exceptions.

Return standardized API responses.

Never expose internal implementation details.

---

# 10. Logging

Use Python logging.

Never use print().

Log

Warnings

Errors

Unexpected exceptions

Never log

Passwords

JWTs

Sensitive personal information

---

# 11. Imports

Import order

1. Standard Library

2. Third-party Packages

3. Local Application Imports

Example

import os

from flask import Blueprint

from app.extensions import db

---

# 12. Comments

Comments explain

WHY

not

WHAT

Good

Member attendance is immutable to preserve audit history.

Bad

Increment x by one.

---

# 13. Functions

Functions should

Have one responsibility

Remain small

Return predictable results

Avoid excessive nesting

---

# 14. Database

Use SQLAlchemy ORM.

Avoid raw SQL.

Always use migrations.

Never modify the database manually.

---

# 15. API Development

Follow API_STANDARDS.md.

Every endpoint must

Validate input

Authenticate

Authorize

Call service

Return standardized response

---

# 16. Git Workflow

Commit frequently.

Each commit should represent one logical change.

Commit messages should be descriptive.

Good

Add member renewal history

Validate attendance schedule

Bad

Fix stuff

Update

Changes

---

# 17. Code Formatting

Formatter

Black

Import Sorting

isort

Linting

Flake8

Future

Ruff

---

# 18. Documentation

Every new feature requires

Code

Tests

Documentation

Migration (if applicable)

---

# 19. Testing

Every business feature should have

Service tests

API tests

Regression tests

---

# 20. Coding Rules

CODE-01 Routes MUST remain thin.

CODE-02 Business logic MUST exist in services.

CODE-03 Models MUST define data only.

CODE-04 Code MUST be readable.

CODE-05 Duplicate code MUST be eliminated.

CODE-06 Functions SHOULD perform one task.

CODE-07 Database changes MUST use migrations.

CODE-08 Logging MUST replace print().

CODE-09 Every feature MUST include documentation.

CODE-10 Code reviews MUST verify compliance with these standards.