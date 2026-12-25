"""Python MCP (JSON-RPC 2.0 over stdio) client wrapper for SolidCraft CLI.

Drives `"C:\\Program Files\\SolidCraft\\solidcraft-cli.exe" mcp --allow-path <dir>`
using official MCP methods (`initialize`, `tools/list`, `tools/call`).
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
from pathlib import Path
from typing import Any

DEFAULT_SOLIDCRAFT_CLI = r"C:\Program Files\SolidCraft\solidcraft-cli.exe"
DEFAULT_ALLOW_PATH = r"e:\Projects\3d-mouse"


class SolidCraftMCPError(RuntimeError):
    """Raised when the SolidCraft MCP server returns an error."""


class SolidCraftMCPClient:
    """Synchronous JSON-RPC 2.0 stdio client for SolidCraft MCP server."""

    def __init__(
        self,
        cli_path: str = DEFAULT_SOLIDCRAFT_CLI,
        allow_path: str = DEFAULT_ALLOW_PATH,
        headless: bool = False,
        in_file: str | None = None,
        render_gpu: bool = False,
        structured: bool = True,
        all_tools: bool = False,
        param_check: str | None = "warn",
    ) -> None:
        self.cli_path = cli_path
        self.allow_path = allow_path
        self.headless = headless
        self.in_file = in_file
        self.render_gpu = render_gpu
        self.structured = structured
        self.all_tools = all_tools
        self.param_check = param_check
        self._proc: subprocess.Popen[bytes] | None = None
        self._req_id = 0
        self._stderr_lines: list[str] = []
        self._stderr_thread: threading.Thread | None = None
        self.server_info: dict[str, Any] = {}

    def __enter__(self) -> "SolidCraftMCPClient":
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def start(self) -> dict[str, Any]:
        cmd = [self.cli_path, "mcp", "--allow-path", self.allow_path]
        if self.headless:
            cmd.append("--headless")
        if self.in_file:
            cmd.extend(["--in", self.in_file])
        if self.render_gpu:
            cmd.append("--render-gpu")
        if self.structured:
            cmd.append("--structured")
        if self.all_tools:
            cmd.append("--all-tools")
        if self.param_check:
            cmd.extend(["--param-check", self.param_check])

        self._proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**os.environ, "SOLIDCRAFT_GPU": os.environ.get("SOLIDCRAFT_GPU", "cpu")},
            bufsize=0,
        )

        def _drain_stderr() -> None:
            assert self._proc and self._proc.stderr
            for raw in iter(self._proc.stderr.readline, b""):
                line = raw.decode("utf-8", errors="replace").rstrip()
                if line:
                    self._stderr_lines.append(line)

        self._stderr_thread = threading.Thread(target=_drain_stderr, daemon=True)
        self._stderr_thread.start()

        init_result = self._request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "opensource-mouse-cad-driver", "version": "1.0.0"},
            },
        )
        self.server_info = init_result
        self._notify("notifications/initialized", {})
        return init_result

    def close(self) -> None:
        if self._proc is None:
            return
        try:
            if self._proc.stdin:
                self._proc.stdin.close()
        except OSError:
            pass
        try:
            self._proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None

    @property
    def stderr_log(self) -> str:
        return "\n".join(self._stderr_lines)

    def _send(self, payload: dict[str, Any]) -> None:
        if not self._proc or not self._proc.stdin:
            raise SolidCraftMCPError("MCP process not started")
        data = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
        self._proc.stdin.write(data)
        self._proc.stdin.flush()

    def _read_message(self) -> dict[str, Any]:
        if not self._proc or not self._proc.stdout:
            raise SolidCraftMCPError("MCP process not started")
        while True:
            raw = self._proc.stdout.readline()
            if not raw:
                rc = self._proc.poll()
                raise SolidCraftMCPError(
                    f"SolidCraft MCP server closed stdout unexpectedly (rc={rc}). Stderr:\n{self.stderr_log}"
                )
            text = raw.decode("utf-8", errors="replace").strip()
            if not text:
                continue
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                # Ignore any non-JSON stray line if present
                continue

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    def _request(self, method: str, params: dict[str, Any] | None = None) -> Any:
        self._req_id += 1
        req_id = self._req_id
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self._send(payload)

        while True:
            msg = self._read_message()
            # Skip server notifications while waiting for response
            if "id" not in msg:
                continue
            if msg["id"] != req_id:
                continue
            if "error" in msg and msg["error"] is not None:
                raise SolidCraftMCPError(f"JSON-RPC error on {method}: {msg['error']}")
            return msg.get("result")

    def list_tools(self) -> list[dict[str, Any]]:
        res = self._request("tools/list", {})
        return res.get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        res = self._request("tools/call", {"name": name, "arguments": arguments or {}})
        is_error = bool(res.get("isError", False))

        # Prefer structuredContent when enabled
        if "structuredContent" in res and res["structuredContent"] is not None:
            sc = res["structuredContent"]
            if is_error:
                raise SolidCraftMCPError(f"Tool '{name}' failed: {sc}")
            return sc.get("result", sc)

        # Fallback to parsing text content
        content = res.get("content", [])
        if is_error:
            err_texts = [c.get("text", str(c)) for c in content]
            raise SolidCraftMCPError(f"Tool '{name}' failed: {' '.join(err_texts)}")

        if len(content) == 1 and content[0].get("type") == "text":
            txt = content[0]["text"]
            try:
                return json.loads(txt)
            except json.JSONDecodeError:
                return txt
        return content

    # --- High-level SolidCraft MCP tool helpers ---

    def skill_reference(self, skill: str, file: str | None = None) -> Any:
        args: dict[str, Any] = {"skill": skill}
        if file:
            args["file"] = file
        return self.call_tool("skill_reference", args)

    def find_commands(self, query: str, params: list[str] | None = None) -> Any:
        args: dict[str, Any] = {"query": query}
        if params:
            args["params"] = params
        return self.call_tool("find_commands", args)

    def describe_command(self, command_id: str) -> Any:
        return self.call_tool("describe_command", {"id": command_id})

    def call_command(self, command_id: str, params: dict[str, Any] | None = None, delta: bool = False) -> Any:
        args: dict[str, Any] = {"id": command_id, "params": params or {}}
        if delta:
            args["delta"] = True
        return self.call_tool("call_command", args)

    def batch(
        self,
        commands: list[dict[str, Any]],
        report: bool = True,
        verbose: bool = False,
        dry_run: bool = False,
    ) -> Any:
        return self.call_tool(
            "batch",
            {
                "commands": commands,
                "report": report,
                "verbose": verbose,
                "dry_run": dry_run,
            },
        )

    def run_script(
        self,
        source: str,
        dry_run: bool = False,
        rollback: bool = True,
        allow_invalid: bool = False,
    ) -> Any:
        return self.call_tool(
            "run_script",
            {
                "source": source,
                "dry_run": dry_run,
                "rollback": rollback,
                "allow_invalid": allow_invalid,
            },
        )

    def inspect_design(self, measure: bool = False, sketches: bool = False) -> Any:
        return self.call_tool("inspect_design", {"measure": measure, "sketches": sketches})

    def measure(self, body: str | None = None, summary: bool = False) -> Any:
        args: dict[str, Any] = {}
        if body:
            args["body"] = body
        if summary:
            args["summary"] = True
        return self.call_tool("measure", args)

    def body_topology(self, body: str, faces: str | None = None) -> Any:
        args: dict[str, Any] = {"body": body}
        if faces:
            args["faces"] = faces
        return self.call_tool("body_topology", args)

    def screenshot(
        self,
        view: str | None = None,
        camera: dict[str, Any] | None = None,
        width: int = 1280,
        height: int = 800,
        source: str = "model",
        labels: str | None = None,
        save_path: str | Path | None = None,
    ) -> Any:
        args: dict[str, Any] = {"source": source, "width": width, "height": height}
        if view:
            args["view"] = view
        if camera:
            args["camera"] = camera
        if labels:
            args["labels"] = labels
        raw = self._request("tools/call", {"name": "screenshot", "arguments": args})
        if raw.get("isError"):
            raise SolidCraftMCPError(f"Tool 'screenshot' failed: {raw}")
        content = raw.get("content", [])
        if save_path and isinstance(content, list):
            import base64

            for item in content:
                if item.get("type") == "image" and item.get("data"):
                    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                    Path(save_path).write_bytes(base64.b64decode(item["data"]))
                    break
        return raw.get("structuredContent", {}).get("result", content)


if __name__ == "__main__":
    # Quick connectivity & capability discovery self-test
    with SolidCraftMCPClient(headless=True) as client:
        tools = client.list_tools()
        print("Connected! Server instructions tail:")
        inst = client.server_info.get("instructions", "")
        print(" ", inst.splitlines()[-1] if inst else "(none)")
        print(f"Core MCP tools ({len(tools)}):", [t["name"] for t in tools])
        design = client.inspect_design(measure=False, sketches=False)
        print("Empty design inspect OK:", list(design.keys()) if isinstance(design, dict) else type(design))
