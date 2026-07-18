from calendar import monthrange
from datetime import date


def add_months(start_date: date, months: int) -> date:
    """
    Adds a number of months to a date while preserving the day when possible.

    Examples:
        2026-01-31 + 1 month = 2026-02-28
        2026-07-15 + 3 months = 2026-10-15
    """

    month = start_date.month - 1 + months
    year = start_date.year + month // 12
    month = month % 12 + 1

    day = min(
        start_date.day,
        monthrange(year, month)[1]
    )

    return date(year, month, day)