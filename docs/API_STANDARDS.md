# Gym Attendance System
# API Standards

Version: 1.0
Status: Active Standard
Last Updated: 2026-07-18

---

# 1. Purpose

This document defines the standards for designing, implementing, and maintaining all REST APIs in the Gym Attendance System.

Every API endpoint MUST follow this standard.

---

# 2. API Versioning

Current Version

/api/v1

Future versions

/api/v2

Breaking changes MUST create a new API version.

---

# 3. REST Principles

Resources use plural nouns.

Examples

/api/v1/members

/api/v1/users

/api/v1/branches

/api/v1/attendance

Nested resources are allowed only when ownership exists.

Example

/api/v1/members/{member_id}/renewals

---

# 4. HTTP Methods

GET

Retrieve resources.

POST

Create resources.

PATCH

Partially update resources.

DELETE

Reserved for future use.

Historical entities (Attendance, MembershipRenewal, Members) MUST NOT expose delete endpoints.

---

# 5. Request Headers

Protected endpoints require

Authorization: Bearer <JWT>

Content-Type: application/json

Accept: application/json

---

# 6. Response Standard

Every response MUST contain

success

message

data

Example

{
    "success": true,
    "message": "Member created successfully.",
    "data": {
        ...
    }
}

Errors

{
    "success": false,
    "message": "Validation failed.",
    "errors": {
        "employee_id": [
            "Employee ID already exists."
        ]
    }
}

---

# 7. HTTP Status Codes

200 OK

Successful GET/PATCH

201 Created

Successful POST

400 Bad Request

Invalid request format

401 Unauthorized

Missing or invalid JWT

403 Forbidden

Authenticated but insufficient permissions

404 Not Found

Requested resource does not exist

409 Conflict

Duplicate resource

422 Unprocessable Entity

Validation failed

500 Internal Server Error

Unexpected server error

---

# 8. Pagination

Collection endpoints MUST support pagination.

Parameters

?page=1

&per_page=20

Defaults

page = 1

per_page = 20

Maximum

per_page = 100

Response

{
    "success": true,
    "data": [],
    "pagination": {
        "page": 1,
        "per_page": 20,
        "total": 250,
        "pages": 13
    }
}

---

# 9. Filtering

Filtering uses query parameters.

Examples

status=active

branch_id=3

role=receptionist

Multiple filters may be combined.

---

# 10. Sorting

Supported parameters

sort

order

Example

sort=full_name

order=asc

Default

Ascending

---

# 11. Searching

Search parameter

q

Example

GET /api/v1/members?q=abebe

Search should support

Employee ID

Member Code

Member Name

---

# 12. Authentication

JWT authentication protects all private endpoints.

Login is the only public endpoint.

---

# 13. Authorization

Role-Based Access Control (RBAC)

Roles

Admin

Operation Manager

Receptionist

Authorization checks belong in the service layer and reusable decorators.

---

# 14. Validation

Validation must occur before business logic executes.

Validation includes

Required fields

Field length

Data type

Enum values

Business rules

---

# 15. Error Handling

APIs MUST return JSON only.

HTML responses are not permitted.

Internal exception details must never be exposed.

---

# 16. Logging

Sensitive data MUST NOT appear in logs.

Passwords

JWTs

QR identifiers

---

# 17. API Rules

API-01 Routes MUST remain thin.

API-02 Services MUST contain business logic.

API-03 Every endpoint MUST return JSON.

API-04 Collection endpoints MUST support pagination.

API-05 Validation errors MUST return HTTP 422.

API-06 Every protected endpoint MUST require JWT authentication.

API-07 Authorization MUST use RBAC.

API-08 Business rules MUST NOT exist inside routes.

API-09 API versions MUST remain backward compatible within the same version.

API-10 Every new endpoint MUST be documented before release.