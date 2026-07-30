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
    MANUAL = "manual"

class DayOfWeek(str, enum.Enum):
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"

class WorkoutSession(str, enum.Enum):
    MORNING = "morning"
    EVENING = "evening"