TEST_CASES = [
    {
        "id": "001",
        "question": "現在幾點？",
        "expected_tools": ["get_current_time"],
    },
    {
        "id": "002",
        "question": "2026-11-28 有哪些行程？",
        "expected_tools": ["search_calendar"],
    },
    {
        "id": "003",
        "question": "我明天有哪些行程？",
        "expected_tools": [
            "get_current_time",
            "search_calendar",
        ],
    },
    {
        "id": "004",
        "question": "2026-12-01 有哪些行程？",
        "expected_tools": ["search_calendar"],
    },
    {
        "id": "005",
        "question": "你好，你可以做什麼？",
        "expected_tools": [],
    },
]