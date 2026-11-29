from datetime import date
from pydantic import BaseModel, ConfigDict


class GetCurrentTimeArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SearchCalendarArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
