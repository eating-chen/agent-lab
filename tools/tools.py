from datetime import datetime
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


def search_calendar(date: str) -> dict:
    """Search calendar events by date.

    Args:
        date: Date in YYYY-MM-DD format.
    """
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date format. Use YYYY-MM-DD.",
        }

    events = MOCK_CALENDAR.get(date, [])

    return {
        "status": "success",
        "date": date,
        "events": events,
        "total_events": len(events),
    }


if __name__ == "__main__":
    print(get_current_time())
    print(search_calendar("2026-11-28"))
