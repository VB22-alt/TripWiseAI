
import asyncio
from datetime import date, timedelta
from typing import Any, cast

from agent.nodes import retrieve_context

async def main():

    # Calculate the upcoming Saturday
    today = date.today()

    days_until_saturday = (5 - today.weekday()) % 7

    if days_until_saturday == 0:
        days_until_saturday = 7

    next_saturday = today + timedelta(
        days=days_until_saturday
    )

    # Create initial agent state
    state = {
        "origin": "Delhi",
        "destination": "Jaipur",
        "budget": 3500,
        "travellers": 1,
        "days": 2,
        "nights": 1,
        "preference": "Sightseeing",
        "start_date": next_saturday.isoformat(),
        "iteration": 0,
        "max_iterations": 2
    }

    print("USER INPUT")
    print("=" * 50)

    print(state)

    # Execute context retrieval node
    result = await retrieve_context(cast(Any, state))

    print("\nUPDATED STATE")
    print("=" * 50)

    if result.get("error"):

        print("Error:", result["error"])
        return

    travel_data = result["travel_data"]

    print("Destination:", travel_data["destination"])

    print(
        "Available trains:",
        len(travel_data["trains"])
    )

    print(
        "Available hotels:",
        len(travel_data["hotels"])
    )

    print(
        "Available activities:",
        len(
            travel_data["destination_info"]["activities"]
        )
    )

    weather_data = result["weather_data"]

    if weather_data:

        print("\nWEATHER FORECAST")

        daily = weather_data["daily"]

        for i in range(len(daily["time"])):

            print("\nDate:", daily["time"][i])

            print(
                "Maximum temperature:",
                daily["temperature_2m_max"][i]
            )

            print(
                "Minimum temperature:",
                daily["temperature_2m_min"][i]
            )

            print(
                "Rain probability:",
                daily["precipitation_probability_max"][i],
                "%"
            )

    else:

        print(result["weather_warning"])

if __name__ == "__main__":
    asyncio.run(main())