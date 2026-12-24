"""Solar Hijri (Jalali) calendar conversion, without third-party packages."""
import datetime
import re


def to_jalali(date):
    """(year, month, day) in the Jalali calendar for a Gregorian date."""
    before_month = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    leap_year = date.year + 1 if date.month > 2 else date.year
    days = (
        355666 + 365 * date.year + (leap_year + 3) // 4 - (leap_year + 99) // 100
        + (leap_year + 399) // 400 + date.day + before_month[date.month - 1]
    )
    year = -1595 + 33 * (days // 12053)
    days %= 12053
    year += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        year += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return year, 1 + days // 31, 1 + days % 31
    return year, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def to_gregorian(year, month, day):
    """Gregorian date for a Jalali one; ValueError if that day does not exist."""
    if not (1300 <= year <= 1500 and 1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("date out of range")
    into_year = (month - 1) * 31 if month < 7 else (month - 7) * 30 + 186
    shifted = year + 1595
    days = -355668 + 365 * shifted + (shifted // 33) * 8 + (shifted % 33 + 3) // 4 + day + into_year
    # `days` counts from 1 January of Gregorian year 0, one leap year before date(1, 1, 1).
    result = datetime.date.fromordinal(days - 365)
    if to_jalali(result) != (year, month, day):
        raise ValueError("no such day")
    return result


def parse(text):
    """Read '1405/10/03' (Persian or Latin digits, / or -) as a Gregorian date."""
    match = re.fullmatch(r"\s*(\d{4})[/-](\d{1,2})[/-](\d{1,2})\s*", text)
    if not match:
        raise ValueError("bad format")
    return to_gregorian(*map(int, match.groups()))  # int() accepts Persian digits
