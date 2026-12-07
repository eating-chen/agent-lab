from datetime import datetime, date
from zoneinfo import ZoneInfo

MOCK_CALENDAR = {
    "2026-11-27": [
        {"title": "AI Agent Study", "start": "19:00", "end": "20:30"},
        {"title": "Basketball", "start": "21:00", "end": "22:00"},
    ],
    "2026-11-28": [
        {"title": "English Reading", "start": "10:00", "end": "11:00"},
        {"title": "LeetCode", "start": "14:00", "end": "15:00"},
    ],
}


def get_current_time() -> str:
    """Get the current date and time in Taiwan."""
    return "2026-11-27T17:00:00+08:00"


def search_calendar(date: date) -> dict:
    """Search calendar events by date.

    Args:
        date: The calendar date to search.
    """
    date_str = date.isoformat()
    events = MOCK_CALENDAR.get(date_str, [])

    return {
        "status": "success",
        "date": date_str,
        "events": events,
        "total_events": len(events),
    }


if __name__ == "__main__":
    print(get_current_time())
    print(search_calendar("2026-11-28"))
