
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Calculator")


# PROMPT 1: Giải thích phép tính
@mcp.prompt()
def explain_calculation(expression: str, result: str) -> str:
    """
    Tạo hướng dẫn giải thích một phép tính.
    """
    return f"""
    Bạn là một giáo viên toán học.

    Hãy giải thích phép tính sau:
    Biểu thức: {expression}
    Kết quả: {result}

    Yêu cầu:
    1. Giải thích các thành phần của phép tính.
    2. Trình bày cách tính từng bước.
    3. Giải thích tại sao có kết quả này.
    4. Sử dụng ngôn ngữ dễ hiểu.
    """


# PROMPT 2: Hướng dẫn học toán
@mcp.prompt()
def math_tutor(topic: str, level: str) -> str:
    """
    Tạo hướng dẫn học toán theo trình độ.
    """
    return f"""
    Bạn là một giáo viên toán học.

    Hãy hướng dẫn người học về chủ đề: {topic}

    Trình độ người học: {level}

    Yêu cầu:
    1. Giới thiệu kiến thức cơ bản.
    2. Đưa ra ví dụ minh họa.
    3. Giải thích từng bước.
    4. Đưa ra một bài tập để người học thực hành.
    """


# PROMPT 3: Phân tích biểu thức toán học
@mcp.prompt()
def analyze_expression(expression: str) -> str:
    """
    Tạo hướng dẫn phân tích biểu thức toán học.
    """
    return f"""
    Bạn là một chuyên gia toán học.

    Hãy phân tích biểu thức: {expression}

    Yêu cầu:
    1. Xác định các thành phần của biểu thức.
    2. Xác định thứ tự thực hiện phép tính.
    3. Phân tích từng bước tính toán.
    4. Đưa ra kết quả cuối cùng.
    5. Giải thích rõ ràng, dễ hiểu.
    """

# Lưu lịch sử phép tính
calculation_history = []


# ==================================
# PHẦN 1: TOOLS
# ==================================

@mcp.tool()
def add(a: int, b: int) -> int:
    """Cộng hai số nguyên."""
    result = a + b

    calculation_history.append({
        "operation": "add",
        "expression": f"{a} + {b}",
        "result": result
    })

    return result


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Trừ hai số nguyên."""
    result = a - b

    calculation_history.append({
        "operation": "subtract",
        "expression": f"{a} - {b}",
        "result": result
    })

    return result


# ==================================
# PHẦN 2: RESOURCES
# ==================================

# Resource 1: Thông tin Calculator
@mcp.resource("calculator://info")
def get_calculator_info() -> str:
    """Cung cấp thông tin giới thiệu Calculator."""
    return """
    Calculator MCP Server

    Chức năng:
    - Cộng hai số nguyên.
    - Trừ hai số nguyên.

    Đây là ứng dụng Calculator được xây dựng
    để tìm hiểu Model Context Protocol.
    """


# Resource 2: Danh sách phép tính
@mcp.resource("calculator://operations")
def get_operations() -> str:
    """Cung cấp danh sách các phép tính hỗ trợ."""
    return """
    Danh sách phép tính:

    1. Addition (add): Phép cộng
    2. Subtraction (subtract): Phép trừ
    """


# Resource 3: Lịch sử phép tính
@mcp.resource("calculator://history")
def get_history() -> str:
    """Cung cấp lịch sử các phép tính."""
    if not calculation_history:
        return "Chưa có phép tính nào."

    history = ""

    for index, item in enumerate(calculation_history, 1):
        history += (
            f"{index}. {item['expression']} "
            f"= {item['result']}\n"
        )

    return history


# ==================================
# CHẠY MCP SERVER
# ==================================

if __name__ == "__main__":
    mcp.run(transport="stdio")
