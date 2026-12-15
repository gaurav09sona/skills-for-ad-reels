"""Socket bridge to the official Blender Lab MCP addon.

Protocol (confirmed from ant.dir.gh.blender.blender-mcp/blmcp/tools_helpers/connection.py):
    request:  {"type": "execute", "code": "...", "strict_json": bool} + "\\0"
    response: {"status": "ok"|"error", "result": ..., "message": ..., "stdout": ..., "stderr": ...} + "\\0"

NOTE: this is NOT the ahujasid/blender-mcp protocol (newline-delimited
{"type": "execute_code", "params": ...}). Blender 5.1 + the Blender Lab
addon on port 9876 only speaks the null-delimited format above.
"""

import json
import os
import socket

_DEFAULT_HOST = "localhost"
_DEFAULT_PORT = 9876
_TIMEOUT = 300.0
_RECV_BUFFER_SIZE = 65536


def get_connection_params() -> tuple[str, int]:
    host = os.environ.get("BLENDER_MCP_HOST", _DEFAULT_HOST)
    port = int(os.environ.get("BLENDER_MCP_PORT", str(_DEFAULT_PORT)))
    return host, port


def send_code(code: str, strict_json: bool = True) -> dict:
    """Execute Python in the connected Blender instance.

    The executed code should assign a JSON-serializable value to a variable
    named ``result`` — that value comes back in the response's "result" key.
    """
    host, port = get_connection_params()
    request = json.dumps({
        "type": "execute",
        "code": code,
        "strict_json": strict_json,
    }) + "\0"

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(_TIMEOUT)
            sock.connect((host, port))
            sock.sendall(request.encode("utf-8"))

            buf = bytearray()
            while True:
                chunk = sock.recv(_RECV_BUFFER_SIZE)
                if not chunk:
                    break
                buf.extend(chunk)
                if b"\0" in buf:
                    break
    except ConnectionRefusedError as ex:
        raise ConnectionError(
            f"Cannot connect to Blender at {host}:{port}. "
            "Open Blender 5.1, enable the Blender Lab MCP addon (N-panel > MCP tab) "
            "and confirm it shows 'Running on port 9876'."
        ) from ex
    except socket.timeout as ex:
        raise ConnectionError(f"Blender connection timed out at {host}:{port}") from ex
    except OSError as ex:
        raise ConnectionError(f"Socket error communicating with Blender at {host}:{port}: {ex}") from ex

    if not buf:
        raise ConnectionError("Empty response from Blender")

    line, _sep, _rest = bytes(buf).partition(b"\0")
    try:
        return json.loads(line.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as ex:
        raise ConnectionError(f"Invalid response from Blender: {ex}") from ex


def run(code: str) -> dict:
    """Run code and normalize the outcome into a structured dict.

    Returns {"ok": True, "result": ..., "stdout": ...} on success or
    {"ok": False, "error": ..., "stdout": ..., "stderr": ...} on failure —
    never raises for in-Blender errors, only for connection problems.
    """
    try:
        resp = send_code(code, strict_json=True)
    except ConnectionError as ex:
        return {"ok": False, "error": str(ex), "error_kind": "connection"}

    if resp.get("status") == "ok":
        out = {"ok": True, "result": resp.get("result")}
        if resp.get("stdout"):
            out["stdout"] = resp["stdout"]
        return out
    return {
        "ok": False,
        "error": resp.get("message", "Unknown Blender error"),
        "error_kind": "blender",
        "stdout": resp.get("stdout"),
        "stderr": resp.get("stderr"),
    }
