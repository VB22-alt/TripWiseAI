import asyncio
import sys
from pathlib import Path
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

SERVER_PATH = (
    Path(__file__).resolve().parent
    / "agent"
    / "mcp_server.py"
)

async def main():
    transport = StdioTransport(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )

    client = Client(transport)

    async with client:

        # List all available MCP tools
        tools = await client.list_tools()

        print("Available MCP tools:")

        for tool in tools:
            print("-", tool.name)

        # Test tool 1
        print("\n--- SEARCH TRAINS AND HOTELS ---")

        search_result = await client.call_tool(
            "search_trains_stays",
            {
                "origin": "Delhi",
                "destination": "Jaipur"
            }
        )

        print(search_result.data)

        # Test tool 2: Expensive itinerary
        print("\n--- BUDGET TEST 1 ---")

        result1 = await client.call_tool(
            "check_budget",
            {
                "origin": "Delhi",
                "destination": "Jaipur",
                "train_id": "T001",
                "hotel_id": "H001",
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

        print(result1.data)

        # Test tool 2: Cheaper itinerary
        print("\n--- BUDGET TEST 2 ---")

        result2 = await client.call_tool(
            "check_budget",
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

        print(result2.data)


if __name__ == "__main__":
    asyncio.run(main())
