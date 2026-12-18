
import asyncio

from agent.nodes import budget_auditor_node
from agent.state import TripState


async def main():

    # STEP 1: Create initial agent state

    state: TripState = {
        "origin": "Delhi",
        "destination": "Jaipur",
        "budget": 3500,
        "travellers": 1,
        "days": 2,
        "nights": 1,
        "preference": "Sightseeing",
        "start_date": "2026-12-19",
        "iteration": 1,
        "max_iterations": 2
    }

    # TEST CASE 1: Expensive itinerary

    print("\n" + "=" * 50)
    print("TEST CASE 1: OVER-BUDGET ITINERARY")
    print("=" * 50)

    state["itinerary"] = {
        "train_id": "T001",
        "hotel_id": "H001",
        "activities": [
            "Hawa Mahal",
            "City Palace"
        ],
        "reasoning": "Premium travel and accommodation."
    }

    result = await budget_auditor_node(state)

    if result.get("error"):
        raise RuntimeError(result["error"])

    # Verify expected results

    assert result["within_budget"] is False
    assert result["budget_result"]["total_cost"] == 5150
    assert result["budget_result"]["remaining_budget"] == -1650

    print("\nTEST CASE 1 PASSED!")

    # TEST CASE 2: Affordable itinerary

    print("\n" + "=" * 50)
    print("TEST CASE 2: WITHIN-BUDGET ITINERARY")
    print("=" * 50)

    state["itinerary"] = {
        "train_id": "T002",
        "hotel_id": "H002",
        "activities": [
            "Hawa Mahal",
            "City Palace",
            "Amer Fort"
        ],
        "reasoning": "Affordable travel and accommodation."
    }

    result = await budget_auditor_node(state)

    if result.get("error"):
        raise RuntimeError(result["error"])

    # Verify expected results

    assert result["within_budget"] is True
    assert result["budget_result"]["total_cost"] == 3250
    assert result["budget_result"]["remaining_budget"] == 250

    print("\nTEST CASE 2 PASSED!")

    print("\n" + "=" * 50)
    print("ALL BUDGET AUDITOR TESTS PASSED!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
