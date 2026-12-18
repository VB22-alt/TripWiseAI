
import asyncio
import json

from datetime import date, timedelta

from agent.graph import trip_agent
from agent.state import TripState


async def main():

    # STEP 1: Calculate upcoming Saturday

    today = date.today()

    days_until_saturday = (
        5 - today.weekday()
    ) % 7

    if days_until_saturday == 0:
        days_until_saturday = 7

    next_saturday = today + timedelta(
        days=days_until_saturday
    )

    # STEP 2: Initialize agent state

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

    print("\n" + "=" * 60)
    print("TRIPWISE AI - WEEKEND TRIP PLANNER")
    print("=" * 60)

    print("\nUSER REQUIREMENTS")

    print(
        json.dumps(
            state,
            indent=2
        )
    )

    # STEP 3: Execute complete LangGraph workflow

    result = await trip_agent.ainvoke(
        state,
        config={
            "recursion_limit": 6
        }
    )

    # STEP 4: Display execution summary

    print("\n" + "=" * 60)
    print("FINAL AGENT RESULT")
    print("=" * 60)

    print(
        "Planning Iterations:",
        result.get("iteration", 0)
    )

    # STEP 5: Check for execution errors

    if result.get("error"):

        print("Status: FAILED")

        print("Error:", result["error"])

        return

    # STEP 6: Check budget approval

    if result.get("within_budget", False):

        budget_result = result.get(
            "budget_result", {}
        )

        total_cost = budget_result["total_cost"]

        # Hard budget constraint

        assert total_cost <= state["budget"]

        print("Status: APPROVED")

        print("\nVERIFIED ITINERARY")

        itinerary = result.get("itinerary", {})

        print("Train ID:", itinerary["train_id"])

        print("Hotel ID:", itinerary["hotel_id"])

        print("Activities:", itinerary["activities"])

        print("\nVERIFIED BUDGET")

        print("User Budget:", state["budget"])

        print("Actual Cost:", total_cost)

        print(
            "Remaining Budget:",
            budget_result["remaining_budget"]
        )

        print("\nCOST BREAKDOWN")

        print(
            json.dumps(
                budget_result["cost_breakdown"],
                indent=2
            )
        )

        print("\nBudget Constraint Test: PASSED")

    else:

        print("Status: NOT APPROVED")

        print(
            "No verified itinerary was found "
            "within the allowed budget."
        )

        print(
            "Feedback:",
            result.get("feedback", "")
        )

    print("\n" + "=" * 60)
    print("AGENT EXECUTION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
