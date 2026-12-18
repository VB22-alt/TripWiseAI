import asyncio
import sys
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

async def main():
    transport=StdioTransport(
        command=sys.executable,
        args=["-m",
              "mcp_server_fetch",
              "--ignore-robots-txt"
              ]
    )

    client=Client(transport)

    async with client:
        tools= await client.list_tools()
        print("Available Fetch MCP tools: ")

        for tool in tools:
            print("-",tool.name)

        latitude=26.9124
        longitude=75.7873

        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={latitude}"
            f"&longitude={longitude}"
            "&daily=temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "weather_code"
            "&timezone=Asia%2FKolkata"
            "&forecast_days=2"
        )
        print("\nFetching weather for Jaipur...")

        result=await client.call_tool(
            "fetch",
            {
                "url": url,
                "raw": True,
                "max_length":10000
            }
        )
        print("\nWeather API response:")
        for content in result.content:
            if content.type == "text":
                print(content.text)

if __name__ == "__main__":
    asyncio.run(main())
