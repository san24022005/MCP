
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "Calculator",
    host="127.0.0.1",
    port=8000
)

@mcp.tool()
def add(a: float, b: float) -> float:
    """Cộng hai số."""
    return a + b

@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Trừ hai số."""
    return a - b

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
