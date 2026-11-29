from tools.schemas import GetCurrentTimeArgs, SearchCalendarArgs
from pydantic import ValidationError
import pytest


def test_get_current_time_valid():
    result = GetCurrentTimeArgs.model_validate({})

    assert result.model_dump() == {}

def test_get_current_time_invalid():
    arguments = {"city": "Taipei"}

    with pytest.raises(ValidationError):
        GetCurrentTimeArgs.model_validate(arguments)

def test_search_calendar_valid():
    arguments = {"date":"2026-11-28"}
    result = SearchCalendarArgs.model_validate(arguments)

    assert result.model_dump(mode="json") == arguments

def test_search_calendar_invalid():
    arguments = {"date":"2026-02-30"}

    with pytest.raises(ValidationError):
        SearchCalendarArgs.model_validate(arguments)


def test_search_calendar_missing_date():
    arguments = {}

    with pytest.raises(ValidationError):
        SearchCalendarArgs.model_validate(arguments)


def test_search_calendar_relative_date():
    arguments = {"date":"tomorrow"}
    
    with pytest.raises(ValidationError):
        SearchCalendarArgs.model_validate(arguments)

def test_search_calendar_extra_field():
    arguments = {"date":"2026-11-28","city":"Taipei"}

    with pytest.raises(ValidationError):
        SearchCalendarArgs.model_validate(arguments)


def test_search_calendar_invalid_json():
    arguments = '{"date":'

    with pytest.raises(ValidationError):
        SearchCalendarArgs.model_validate_json(arguments)