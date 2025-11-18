import os
from fastmcp import FastMCP 
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

mcp = FastMCP(name="MyToolServer")


@mcp.tool(
    name="simple_calculator",
    description="Performs basic arithmetic operations (+, -, *, /)."
)
def calculator(a: float, b: float, operation: str) -> str:
    """
    Performs a basic arithmetic operation between two numbers.

    Args:
        a (float): The first number.
        b (float): The second number.
        operation (str): The operation symbol ('+', '-', '*', or '/').

    Returns:
        str: Result message or error description.
    """
    try:
        if operation == '+':
            result = a + b
        elif operation == '-':
            result = a - b
        elif operation == '*':
            result = a * b
        elif operation == '/':
            if b == 0:
                return "Error: Cannot divide by zero."
            result = a / b
        else:
            return f"Error: Unknown operation '{operation}'. Use +, -, *, or /."
        print(f"Success: {a} {operation} {b} = {result}")
        return f"Success: {a} {operation} {b} = {result}"
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool(
    name="tavily_web_search",
    description="A powerful web search tool. Use this to find real-time information, news, or answer questions about current events."
)
def tavily_web_search(query: str) -> str:
    """Performs a web search using Tavily."""
    try:
        search_result = tavily_client.search(query, search_depth="basic", max_results=2)
        print(str([item.get("content", "No content found") for item in search_result.get("results", [])]))
        return str([item.get("content", "No content found") for item in search_result.get("results", [])])
    except Exception as e:
        return f"Error performing search: {str(e)}"



if __name__ == "__main__":
    print("Starting MCP Server on port 8001...")
    mcp.run(transport="http", host="127.0.0.1", port=8001, path="/mcp")