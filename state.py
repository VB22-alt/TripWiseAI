
from typing import TypedDict, Any, Required


class TripState(TypedDict, total=False):

    # Required user inputs
    origin: Required[str]
    destination: Required[str]
    budget: Required[int]
    travellers: Required[int]
    days: Required[int]
    nights: Required[int]
    preference: Required[str]
    start_date: Required[str]

    # Retrieved information
    travel_data: dict[str, Any]
    weather_data: dict[str, Any]
    weather_warning: str

    # Generated itinerary
    itinerary: dict[str, Any]

    # Budget evaluation
    budget_result: dict[str, Any]
    feedback: str
    within_budget: bool

    # Iteration tracking
    iteration: int
    max_iterations: int

    # Final output
    final_response: str
    error: str
