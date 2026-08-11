from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class HolidayCreate(BaseModel):
    holiday_date: date
    name: str = Field(min_length=1, max_length=150)
    country: str | None = Field(default=None, max_length=50)


class HolidayResponse(HolidayCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str
