from pydantic import BaseModel, Field


class Itinerary(BaseModel):

    train_id: str
    hotel_id: str
    activities: list[str] = Field(min_length=1)
    reasoning: str