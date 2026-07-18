# Architecture Decision Records (ADR)

---

## ADR-001

Title

Members are never physically deleted.

Status

Accepted

Reason

Attendance history must remain intact.

---

## ADR-002

Title

Attendance is immutable.

Status

Accepted

Reason

Attendance records are legal operational history.

---

## ADR-003

Title

Membership renewal history is append-only.

Status

Accepted

Reason

Renewals must remain auditable.

---

## ADR-004

Title

Attendance supports QR and Employee ID.

Status

Accepted

Reason

Receptionists require a fallback when QR scanning is unavailable.

---

## ADR-005

Title

Branch transfers affect future attendance only.

Status

Accepted

Reason

Historical attendance must preserve the original branch.

---

## ADR-006

Title

Business logic resides in services.

Status

Accepted

Reason

Maintain clean separation between HTTP handling and domain logic.

---

## ADR-007

Title

Database stores all timestamps in UTC.

Status

Accepted

Reason

Avoid timezone inconsistencies across deployments.

---

## ADR-008

Title

Authorization uses Role-Based Access Control (RBAC).

Status

Accepted

Reason

Different staff roles require different permissions.

---

## ADR-009

Title

One attendance record per member per day.

Status

Accepted

Reason

Prevent duplicate attendance.

---

## ADR-010

Title

Member identification supports QR and Employee ID.

Status

Accepted

Reason

Different identification methods should reuse the same attendance validation logic.