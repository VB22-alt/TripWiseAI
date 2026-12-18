
import asyncio

from agent.mcp_client import get_mcp_tools
from agent.utils import extract_mcp_json

async def main():

    tools = await get_mcp_tools()

    print("ALL AVAILABLE MCP TOOLS")
    print("=" * 50)

    for tool in tools:

        print("\nTool Name:", tool.name)
        print("Description:", tool.description)

    print("\nTotal tools:", len(tools))

    # Create a dictionary of tools
    tool_map = {
        tool.name: tool
        for tool in tools
    }

    # Test the travel search tool
    print("\n" + "=" * 50)
    print("TRAVEL SEARCH")

    travel_result = await tool_map[
        "search_trains_stays"
    ].ainvoke(
        {
            "origin": "Delhi",
            "destination": "Jaipur"
        }
    )

    travel_data = extract_mcp_json(travel_result)

    print(travel_data)
    print("\nDestination:", travel_data["destination"])

    # Test the budget verification tool
    print("\n" + "=" * 50)
    print("BUDGET VERIFICATION")

    budget_result = await tool_map[
        "check_budget"
    ].ainvoke(
        {
            "origin": "Delhi",
            "destination": "Jaipur",
            "train_id": "T002",
            "hotel_id": "H002",
            "activities": [
                "Hawa Mahal",
                "City Palace",
                "Amer Fort"
            ],
            "travellers": 1,
            "days": 2,
            "nights": 1,
            "budget": 3500
        }
    )

    budget_data = extract_mcp_json(budget_result)

    print(budget_data)
    print("\nTotal cost:", budget_data["total_cost"])
    print("Within budget:", budget_data["within_budget"])

    # Test the weather tool
    print("\n" + "=" * 50)
    print("LIVE WEATHER")

    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=26.9124"
        "&longitude=75.7873"
        "&daily=temperature_2m_max,"
        "temperature_2m_min,"
        "precipitation_probability_max,"
        "weather_code"
        "&timezone=Asia%2FKolkata"
        "&forecast_days=2"
    )

    weather_result = await tool_map[
        "fetch"
    ].ainvoke(
        {
            "url": url,
            "raw": True,
            "max_length": 10000
        }
    )

    weather_data = extract_mcp_json(weather_result)

    print(weather_data)
    print("\nForecast dates:", weather_data["daily"]["time"])
    print(
        "Rain probability:",
        weather_data["daily"]["precipitation_probability_max"]
    )

if __name__ == "__main__":
    asyncio.run(main())