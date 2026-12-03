"""Opt-in native drawer writer. The host cannot select a database, executable or wing."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys

ID = re.compile(r"[A-Za-z0-9._-]{1,128}")
NAME = re.compile(r"[A-Za-z0-9_-]{1,80}")
EMBEDDING_DEVICES = frozenset({"auto", "cpu", "cuda", "coreml", "dml"})
MAX_TEXT = 60000
SAVE_TOOL = {
    "name": "smurf_save_message",
    "description": "On explicit request save one supplied user or assistant text to the locally selected MemPalace wing. Use stable source IDs when known. This tool cannot read chat history.",
    "inputSchema": {
        "type": "object", "additionalProperties": False,
        "required": ["conversation_id", "message_id", "role", "text"],
        "properties": {
            "conversation_id": {"type": "string", "pattern": ID.pattern, "maxLength": 128},
            "message_id": {"type": "string", "pattern": ID.pattern, "maxLength": 128},
            "role": {"enum": ["user", "assistant"]},
            "text": {"type": "string", "minLength": 1, "maxLength": MAX_TEXT},
        },
    },
    "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
}


def writer_settings(cfg):
    settings = cfg.get("ingest")
    if not isinstance(settings, dict) or settings.get("enabled") is not True:
        return None
    wing, room, python = (settings.get(k) for k in ("wing", "room", "native_python"))
    if not all(isinstance(v, str) and NAME.fullmatch(v) for v in (wing, room)):
        return None
    if wing not in cfg["wings"] or not isinstance(python, str):
        return None
    if not Path(python).is_absolute() or not Path(python).is_file():
        return None
    if "embedding_device" in settings:
        device = settings["embedding_device"]
        if not isinstance(device, str) or device not in EMBEDDING_DEVICES:
            return None
    return settings


def save(cfg, message, *, origin="manual"):
    settings = writer_settings(cfg)
    if not settings:
        return {"message": "Native writing is disabled or its local configuration is incomplete."}, True
    if not isinstance(message, dict) or set(message) != set(SAVE_TOOL["inputSchema"]["required"]):
        return {"message": "Supply conversation_id, message_id, role and text."}, True
    if not all(isinstance(message[k], str) and ID.fullmatch(message[k]) for k in ("conversation_id", "message_id")):
        return {"message": "Source IDs must be 1–128 ASCII letters, digits, dots, underscores or dashes."}, True
    role, content = message["role"], message["text"]
    if role not in ("assistant", "user") or not isinstance(content, str) or not content.strip() or len(content) > MAX_TEXT:
        return {"message": "A user or assistant text of up to 60000 characters is required."}, True
    source = "/".join([origin, message["conversation_id"], message["message_id"], role])
    # Native IDs are content-derived. Include provenance so two distinct "yes"
    # messages stay distinct, while retrying the same event remains idempotent.
    args = {"wing": settings["wing"], "room": settings["room"], "source_file": source,
            "content": source + "\n\n" + content, "added_by": "smurf"}
    frames = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "smurf", "version": "0.4.5"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "mempalace_add_drawer", "arguments": args}},
    ]
    env = None
    if "embedding_device" in settings:
        env = dict(os.environ, MEMPALACE_EMBEDDING_DEVICE=settings["embedding_device"])
    try:
        child = subprocess.run(
            [settings["native_python"], "-I", "-B", str(Path(__file__).resolve()), "--native", str(cfg["db"])],
            input="".join(json.dumps(f) + "\n" for f in frames), capture_output=True,
            encoding="utf-8", errors="replace", timeout=90, check=True, env=env,
        )
        responses = [json.loads(line) for line in child.stdout.splitlines() if line.strip()]
        reply = next(r for r in responses if r.get("id") == 2)["result"]
        result = json.loads(reply["content"][0]["text"])
        if result.get("success") is True and isinstance(result.get("drawer_id"), str):
            return {"drawer_id": result["drawer_id"], "source": source, "duplicate": result.get("reason") == "already_exists"}, False
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration, subprocess.SubprocessError):
        pass
    return {"message": "No native write receipt. Check the MemPalace runtime, backend, writer lease and model availability. Retry with the same IDs."}, True


def run_native(database):
    # Start the installed MCP entry point, including its writer-lease and
    # integrity checks. Refuse a runtime pointing to a different backend.
    from mempalace.config import MempalaceConfig
    db = Path(database).resolve(strict=True)
    os.environ["MEMPALACE_PALACE_PATH"] = str(db.parent)
    cfg = MempalaceConfig()
    files = {"chroma": "chroma.sqlite3", "sqlite_exact": "sqlite_exact.sqlite3", "rust_exact": "sqlite_exact.sqlite3"}
    if files.get(cfg.backend) != db.name or cfg.collection_name != "mempalace_drawers":
        raise SystemExit("Native backend or collection differs from recall configuration.")
    sys.argv = ["mempalace-mcp", "--palace", str(db.parent)]
    from mempalace.mcp_server import main
    # MCP frames on redirected Windows pipes must use UTF-8.
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    main()


def hook(event, cfg):
    settings = writer_settings(cfg)
    if not settings or not isinstance(event, dict):
        return
    scope = settings.get("auto_project")
    cwd = event.get("cwd")
    if not isinstance(scope, str) or not isinstance(cwd, str) or not Path(scope).is_absolute() or not Path(cwd).is_absolute():
        return
    if Path(cwd).resolve() != Path(scope).resolve():
        return
    fields = {"UserPromptSubmit": ("user", "prompt"), "Stop": ("assistant", "last_assistant_message")}
    event_name = event.get("hook_event_name")
    if event_name not in fields:
        return
    role, field = fields[event_name]
    if not event.get(field):
        return
    receipt, error = save(cfg, {"conversation_id": event.get("session_id"), "message_id": event.get("turn_id"),
                                "role": role, "text": event[field]}, origin="codex")
    if error:
        raise ValueError(receipt["message"])


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--native":
        run_native(sys.argv[2])
    elif sys.argv[1:] == ["--hook"]:
        from readonly_mcp import load_config
        try:
            hook(json.load(sys.stdin.buffer), load_config()[0])
        except (ValueError, TypeError, OSError) as exc:
            print("SMURF hook could not save this event: " + type(exc).__name__, file=sys.stderr)
            sys.exit(1)
        print("{}")
    else:
        sys.exit("Use the configured SMURF MCP tool or host hook.")
