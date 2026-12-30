import asyncio
import json
import sys
from pathlib import Path

import ollama
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.types import CallToolResult, Tool


MODEL = "qwen2.5:0.5b"

server_file = Path(__file__).with_name("add.py")
server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(server_file)],
    cwd=str(server_file.parent),
)


def plan_format(tools: list[Tool]) -> dict[str, object]:
    return {
        "type": "object",
        "properties": {
            "calls": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "tool": {
                            "type": "string",
                            "enum": [tool.name for tool in tools],
                        },
                        "arguments": {"type": "object"},
                    },
                    "required": ["tool", "arguments"],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["calls"],
        "additionalProperties": False,
    }


def tool_result_text(result: CallToolResult) -> str:
    if result.structuredContent is not None:
        content = json.dumps(result.structuredContent, ensure_ascii=False)
    else:
        content = "\n".join(
            item.text for item in result.content if item.type == "text"
        )

    if result.isError:
        return f"Tool error: {content}"
    return content or "The tool returned no content."


async def chat(session: ClientSession, tools: list[Tool]) -> None:
    tool_names = {tool.name for tool in tools}
    tool_descriptions = "\n".join(
        f"- {tool.name}: {tool.description or ''}; schema: "
        f"{json.dumps(tool.inputSchema, ensure_ascii=False)}"
        for tool in tools
    )
    ollama_client = ollama.AsyncClient()
    print(f"Đã kết nối Ollama ({MODEL}) và MCP. Nhập quit để thoát.")

    while True:
        try:
            question = await asyncio.to_thread(input, "Bạn> ")
        except EOFError:
            break

        question = question.strip()
        if question.lower() in {"quit", "exit"}:
            break
        if not question:
            continue

        plan_response = await ollama_client.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Phân tích yêu cầu và lập danh sách TẤT CẢ phép tính "
                        "người dùng yêu cầu. Chọn tool phù hợp trong danh sách "
                        "sau, mỗi phép tính là một call riêng:\n"
                        f"{tool_descriptions}\n"
                        "Quy tắc: tổng/cộng là add; hiệu/trừ là subtract. "
                        "Với yêu cầu gồm cả tổng và hiệu, phải tạo cả hai call. "
                        "Với subtract, giữ đúng thứ tự a trừ b. Không tự tính "
                        "và chỉ xuất JSON theo schema."
                    ),
                },
                {"role": "user", "content": question},
            ],
            format=plan_format(tools),
            options={"temperature": 0},
        )

        try:
            plan = json.loads(plan_response.message.content)
        except json.JSONDecodeError as error:
            raise RuntimeError("Ollama trả về kế hoạch tool không hợp lệ.") from error

        if not isinstance(plan, dict) or not isinstance(plan.get("calls"), list):
            raise RuntimeError("Kế hoạch từ Ollama thiếu danh sách calls hợp lệ.")

        tool_results: list[dict[str, object]] = []
        for call in plan["calls"]:
            if not isinstance(call, dict):
                raise RuntimeError("Một call trong kế hoạch Ollama không hợp lệ.")

            tool_name = call.get("tool")
            arguments = call.get("arguments")
            if not isinstance(tool_name, str):
                raise RuntimeError("Tên tool trong kế hoạch Ollama không hợp lệ.")
            if tool_name not in tool_names:
                raise RuntimeError(f"Ollama chọn tool không tồn tại: {tool_name}")
            if not isinstance(arguments, dict):
                raise RuntimeError(f"Arguments của tool {tool_name} không hợp lệ.")

            print(f"Đang gọi tool {tool_name}...")
            result = await session.call_tool(tool_name, arguments)
            tool_results.append(
                {
                    "tool": tool_name,
                    "arguments": arguments,
                    "result": tool_result_text(result),
                    "is_error": result.isError,
                }
            )

        answer = await ollama_client.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Trả lời ngắn gọn bằng tiếng Việt. Dùng kết quả MCP "
                        "được cung cấp làm nguồn sự thật; liệt kê mọi phép tính "
                        "được yêu cầu. Không suy đoán hoặc tự tạo kết quả. "
                        "Nếu không có kết quả MCP, hãy yêu cầu người dùng làm rõ."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Câu hỏi: {question}\n"
                        "Kết quả MCP đã xác thực:\n"
                        f"{json.dumps(tool_results, ensure_ascii=False)}"
                    ),
                },
            ],
            options={"temperature": 0},
        )
        print(f"Trợ lý> {answer.message.content}")


async def main() -> None:
    print("Đang khởi động MCP client...", flush=True)
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await session.list_tools()
            print("Đã kết nối. Tools:", ", ".join(tool.name for tool in response.tools))
            await chat(session, response.tools)


if __name__ == "__main__":
    asyncio.run(main())
