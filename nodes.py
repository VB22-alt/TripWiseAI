
import json
import asyncio

from datetime import date, timedelta
from urllib.parse import urlencode

from langchain_core.messages import SystemMessage, HumanMessage

from config import llm
from agent.state import TripState
from agent.mcp_client import get_mcp_tools
from agent.utils import extract_mcp_json
from agent.prompts import PLANNER_SYSTEM_PROMPT
from agent.schemas import Itinerary

async def retrieve_context(state: TripState):

    print("\n[NODE] Context Retrieval Started")

    # Retrieve all available MCP tools
    tools = await get_mcp_tools()

    tool_map = {
        tool.name: tool
        for tool in tools
    }

    # STEP 1: Retrieve travel information

    travel_result = await tool_map[
        "search_trains_stays"
    ].ainvoke(
        {
            "origin": state["origin"],
            "destination": state["destination"]
        }
    )

    travel_data = extract_mcp_json(travel_result)

    # Check whether travel options exist
    if travel_data.get("status") != "success":

        return {
            "error": travel_data.get(
                "message",
                "Travel information could not be retrieved."
            )
        }

    print("Travel information retrieved successfully.")

    # STEP 2: Extract destination coordinates

    destination_info = travel_data["destination_info"]

    latitude = destination_info["latitude"]
    longitude = destination_info["longitude"]

    # STEP 3: Calculate trip dates

    start_date = date.fromisoformat(state["start_date"])

    end_date = start_date + timedelta(
        days=state["days"] - 1
    )

    # STEP 4: Prepare the weather API URL

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "weather_code"
        ),
        "timezone": "Asia/Kolkata",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }

    url = (
        "https://api.open-meteo.com/v1/forecast?"
        + urlencode(params)
    )

    # STEP 5: Retrieve live weather information

    weather_data = {}
    weather_warning = ""

    try:

        weather_result = await tool_map[
            "fetch"
        ].ainvoke(
            {
                "url": url,
                "raw": True,
                "max_length": 10000
            }
        )

        weather_data = extract_mcp_json(
            weather_result
        )

        if (
            weather_data.get("error")
            or not weather_data.get("daily")
        ):
            raise ValueError(
                "Valid weather forecast not available."
            )

        expected_dates = [
            (start_date + timedelta(days=i)).isoformat()
            for i in range(state["days"])
        ]

        if weather_data["daily"].get("time") != expected_dates:
            raise ValueError(
                "Forecast does not cover the requested dates."
            )

        print("Weather information retrieved successfully.")

    except Exception as e:

        weather_data = {}

        weather_warning = (
            "Live weather information is unavailable. "
            "The itinerary will be planned without "
            "weather-based recommendations."
        )

        print("Weather retrieval failed:", str(e))

    # STEP 6: Return updated state

    print("Context Retrieval Completed.")

    return {
        "travel_data": travel_data,
        "weather_data": weather_data,
        "weather_warning": weather_warning,
        "error": ""
    }


async def planner_node(state: TripState):

    print("\n[NODE] Planner Started")

    # STEP 1: Track the current iteration

    iteration = state.get("iteration", 0) + 1

    print("Planning iteration:", iteration)

    # STEP 2: Check travel data

    travel_data = state.get("travel_data")

    if not travel_data:
        return {
            "error": "Travel data is unavailable.",
            "within_budget": False,
            "itinerary": {},
            "iteration": iteration
        }

    # STEP 3: Prepare information for the LLM

    planner_input = {
        "user_requirements": {
            "origin": state["origin"],
            "destination": state["destination"],
            "budget": state["budget"],
            "travellers": state["travellers"],
            "days": state["days"],
            "nights": state["nights"],
            "preference": state["preference"],
            "start_date": state["start_date"]
        },

        "travel_data": travel_data,

        "weather_data": state.get(
            "weather_data", {}
        ),

        "weather_warning": state.get(
            "weather_warning", ""
        ),

        "previous_itinerary": state.get(
            "itinerary", {}
        ),

        "previous_budget_result": state.get(
            "budget_result", {}
        ),

        "auditor_feedback": state.get(
            "feedback", ""
        )
    }

    # STEP 4: Create messages for the LLM

    messages = [
        SystemMessage(
            content=PLANNER_SYSTEM_PROMPT
        ),

        HumanMessage(
            content=json.dumps(
                planner_input,
                indent=2,
                ensure_ascii=False
            )
        )
    ]

    try:

        # STEP 5: Configure structured output

        structured_llm = llm.with_structured_output(
            Itinerary,
            method="json_schema"
        )

        # STEP 6: Generate itinerary

        print("Generating itinerary using Qwen3...")

        response = await asyncio.wait_for(
        structured_llm.ainvoke(messages),
        timeout=180
        )
        if not isinstance(response, Itinerary):
            raise ValueError("Invalid itinerary response.")

        # STEP 7: Convert response to dictionary

        itinerary = response.model_dump()

        print("Generated itinerary:")

        print(
            json.dumps(
                itinerary,
                indent=2,
                ensure_ascii=False
            )
        )

        print("Planner Completed.")

        # STEP 8: Update the agent state

        return {
            "itinerary": itinerary,
            "iteration": iteration,
            "budget_result": {},
            "within_budget": False,
            "error": ""
        }

    except Exception as e:

        print("Planner failed:", str(e))

        return {
            "itinerary": {},
            "budget_result": {},
            "within_budget": False,
            "error": f"Planning failed: {str(e)}",
            "iteration": iteration
        }


async def budget_auditor_node(state: TripState):

    print("\n[NODE] Budget Auditor Started")

    # STEP 1: Retrieve generated itinerary

    itinerary = state.get("itinerary")

    if not itinerary:

        return {
            "error": "No itinerary available for verification.",
            "within_budget": False
        }

    try:

        # STEP 2: Retrieve MCP tools

        tools = await get_mcp_tools()

        tool_map = {
            tool.name: tool
            for tool in tools
        }

        # STEP 3: Call the budget verification tool

        budget_response = await tool_map[
            "check_budget"
        ].ainvoke(
            {
                "origin": state["origin"],
                "destination": state["destination"],
                "train_id": itinerary["train_id"],
                "hotel_id": itinerary["hotel_id"],
                "activities": itinerary["activities"],
                "travellers": state["travellers"],
                "days": state["days"],
                "nights": state["nights"],
                "budget": state["budget"]
            }
        )

        # STEP 4: Extract the JSON response

        budget_result = extract_mcp_json(
            budget_response
        )

        # STEP 5: Validate the tool response

        if budget_result.get("status") != "success":

            return {
                "budget_result": budget_result,
                "within_budget": False,
                "error": budget_result.get(
                    "message",
                    "Budget verification failed."
                )
            }

        # STEP 6: Extract budget information

        total_cost = budget_result["total_cost"]

        remaining_budget = budget_result[
            "remaining_budget"
        ]

        within_budget = budget_result[
            "within_budget"
        ]

        print("\nBUDGET VERIFICATION")
        print("=" * 50)

        print("User Budget:", state["budget"])

        print("Actual Cost:", total_cost)

        print("Remaining Budget:", remaining_budget)

        print("Within Budget:", within_budget)

        print("\nCost Breakdown:")

        print(
            json.dumps(
                budget_result["cost_breakdown"],
                indent=2
            )
        )

        # STEP 7: Generate feedback

        if within_budget:

            feedback = (
                "The itinerary is within the user's budget."
            )

            print("\nItinerary approved.")

        else:

            exceeded_amount = total_cost - state["budget"]

            feedback = (
                f"The itinerary exceeds the budget by "
                f"Rs. {exceeded_amount}. "
                f"The actual total cost is Rs. {total_cost}, "
                f"while the maximum allowed budget is "
                f"Rs. {state['budget']}. "
                "Select cheaper train or hotel options, "
                "or reduce activity expenses. "
                "Use only the available travel dataset."
            )

            print("\nItinerary rejected.")

        print("Feedback:", feedback)

        print("Budget Auditor Completed.")

        # STEP 8: Return updated state

        return {
            "budget_result": budget_result,
            "within_budget": within_budget,
            "feedback": feedback,
            "error": ""
        }

    except Exception as e:

        print("Budget Auditor failed:", str(e))

        return {
            "budget_result": {},
            "within_budget": False,
            "error": f"Budget verification failed: {str(e)}"
        }
