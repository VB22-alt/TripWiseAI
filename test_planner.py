
import asyncio
import json

from datetime import date, timedelta

from agent.nodes import retrieve_context, planner_node
from agent.state import TripState


async def main():

    # STEP 1: Calculate the upcoming Saturday

    today = date.today()

    days_until_saturday = (
        5 - today.weekday()
    ) % 7

    if days_until_saturday == 0:
        days_until_saturday = 7

    next_saturday = today + timedelta(
        days=days_until_saturday
    )

    # STEP 2: Create initial agent state

    state: TripState = {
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

    print("USER REQUIREMENTS")
    print("=" * 50)

    print(state)

    # STEP 3: Execute Context Retrieval Node

    context_result = await retrieve_context(state)

    if context_result.get("error"):

        print("Error:", context_result["error"])
        return

    state["travel_data"] = context_result.get(
        "travel_data", {}
    )

    state["weather_data"] = context_result.get(
        "weather_data", {}
    )

    state["weather_warning"] = context_result.get(
        "weather_warning", ""
    )

    # STEP 4: Execute Planner Node

    planner_result = await planner_node(state)

    if planner_result.get("error"):

        print("Error:", planner_result["error"])
        return

    state["itinerary"] = planner_result.get(
        "itinerary", {}
    )

    state["iteration"] = planner_result.get(
        "iteration", 0
    )

    # STEP 5: Display generated itinerary

    print("\nFINAL PLANNER OUTPUT")
    print("=" * 50)

    print(
        json.dumps(
            state.get("itinerary", {}),
            indent=2,
            ensure_ascii=False
        )
    )

    print("\nIteration:", state.get("iteration", 0))

    print("Budget verification: Pending")


if __name__ == "__main__":
    asyncio.run(main())


