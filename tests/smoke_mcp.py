"""Exercise a real MCP client/server exchange over stdio and loopback HTTP."""
import argparse
import asyncio
import json
from pathlib import Path
import socket
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

ROOT = Path(__file__).resolve().parents[1]
NAME = "skills-for-dev-skills"
FILES = {
    "skill": "SKILL.md",
    "author-and-implement": "references/author-and-implement.md",
    "github-and-directories": "references/github-and-directories.md",
    "runtime-and-delivery": "references/runtime-and-delivery.md"
}


async def check(read, write, label):
    async with ClientSession(read, write) as session:
        info = await session.initialize()
        assert info.serverInfo.name == NAME
        resources = (await session.list_resources()).resources
        assert {str(r.uri) for r in resources} == {f"skill://{NAME}/{f}" for f in FILES.values()}
        tools = (await session.list_tools()).tools
        assert [t.name for t in tools] == ["get_guidelines"]
        prefix = ROOT / "skills" / NAME
        for key, file in FILES.items():
            expected = (prefix / file).read_text(encoding="utf-8")
            result = await session.read_resource(f"skill://{NAME}/{file}")
            assert result.contents[0].text == expected and result.contents[0].mimeType == "text/markdown"
            result = await session.call_tool("get_guidelines", {"document": key})
            assert not result.isError and result.content[0].text == expected
        default = await session.call_tool("get_guidelines", {})
        assert not default.isError and default.content[0].text == (prefix / FILES["skill"]).read_text(encoding="utf-8")
        assert (await session.call_tool("get_guidelines", {"document": "missing-guide"})).isError
    print(f"PASS {label}: {len(FILES)} resources and guideline texts, default and unknown key", flush=True)


async def run(docker):
    # Use a non-root cwd without racing Windows directory-handle cleanup.
    work = ROOT / "tests"
    if docker:
        config = json.loads((ROOT / "mcp.json").read_text(encoding="utf-8"))["mcpServers"][NAME]
        params = StdioServerParameters(**config, cwd=work)
    else:
        params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server.py")], cwd=work)
    async with stdio_client(params) as streams:
        await check(*streams, "docker-stdio" if docker else "stdio")
    if docker:
        return
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "server.py"), "--transport", "streamable-http", "--port", str(port)],
        cwd=work, stdin=subprocess.DEVNULL,
    )
    try:
        for _ in range(300):
            if proc.poll() is not None:
                raise RuntimeError(f"HTTP server exited: {proc.returncode}")
            try:
                _, writer = await asyncio.open_connection("127.0.0.1", port)
            except OSError:
                await asyncio.sleep(0.1)
            else:
                writer.close()
                await writer.wait_closed()
                break
        else:
            raise TimeoutError("HTTP server did not start")
        async with streamable_http_client(f"http://127.0.0.1:{port}/mcp") as (read, write, _):
            await check(read, write, "streamable-http")
    finally:
        if sys.platform == "win32" and proc.poll() is None:
            # A Windows venv can launch a child interpreter. End only our owned test process tree.
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        else:
            proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docker", action="store_true", help="test the local image via mcp.json instead")
    asyncio.run(asyncio.wait_for(run(parser.parse_args().docker), timeout=120))
