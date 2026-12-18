import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

SERVER_PATH = Path(__file__).resolve().parent / "mcp_server.py"

def create_mcp_client():

    client = MultiServerMCPClient(
        {
            "travel": {
                "command": sys.executable,
                "args": [str(SERVER_PATH)],
                "transport": "stdio"
            },

            "weather": {
                "command": sys.executable,
                "args": [
                    "-m",
                    "mcp_server_fetch",
                    "--ignore-robots-txt"
                ],
                "transport": "stdio"
            }
        }
    )

    return client

async def get_mcp_tools():

    client = create_mcp_client()

    tools = await client.get_tools()

    return tools