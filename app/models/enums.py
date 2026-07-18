import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OPERATION_MANAGER = "operation_manager"
    RECEPTIONIST = "receptionist"

class MemberStatus(str, enum.Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    EXPIRED = "expired"

class AttendanceMethod(str, enum.Enum):
    QR = "qr"
    EMPLOYEE_ID = "employee_id"