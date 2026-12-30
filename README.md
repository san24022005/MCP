# Calculator MCP

Dự án mẫu về Model Context Protocol (MCP), cung cấp các tool cộng và trừ hai số bằng Python.

## Yêu cầu

- Python 3.12 trở lên
- [uv](https://docs.astral.sh/uv/)
- Ollama nếu chạy `client.py`

## Cài đặt

Từ thư mục dự án:

```powershell
uv sync
```

Cài model Ollama được `client.py` sử dụng:

```powershell
ollama pull qwen2.5:0.5b
```

Nếu Ollama báo `timed out waiting for server to start`, khởi động server trực tiếp trong một cửa sổ terminal:

```powershell
ollama serve
```

Giữ cửa sổ này chạy, mở terminal khác rồi tải model hoặc kiểm tra server:

```powershell
ollama pull qwen2.5:0.5b
ollama list
```

## Chạy MCP server

### Chạy server STDIO cơ bản

```powershell
uv run python add.py
```

Server này cung cấp hai tool `add` và `subtract`. Đây là server được client và cấu hình MCP trong VS Code sử dụng.

### Chạy client kết nối Ollama

Mở Ollama trước, sau đó chạy:

```powershell
uv run python client.py
```

Nhập yêu cầu bằng tiếng Việt, ví dụ:

```text
Tính 12 cộng 8 và 20 trừ 7
```

Nhập `quit` hoặc `exit` để thoát.

### Chạy server HTTP

```powershell
uv run python calculator_http.py
```

Server chạy tại `http://127.0.0.1:8000`. Trong MCP Inspector, sử dụng URL:

```text
http://127.0.0.1:8000/mcp
```

Để kiểm tra trực tiếp bằng MCP Inspector:

```powershell
uv run mcp dev add.py
```

Hoặc:

```powershell
npx @modelcontextprotocol/inspector uv run python add.py
```

### Chạy bản Calculator đầy đủ

```powershell
uv run python calculator.py
```

Bản này bổ sung prompts, resources và lưu lịch sử phép tính trong server STDIO.

## Sử dụng trong VS Code

Cấu hình có sẵn tại [`.vscode/mcp.json`](.vscode/mcp.json). Mở Command Palette, chạy `MCP: List Servers`, sau đó khởi động server `calculator`.