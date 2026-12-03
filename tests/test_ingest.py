import json
from contextlib import closing
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_mcp import bridge, make_chroma
import ingest


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        db = self.root / "chroma.sqlite3"
        make_chroma(db)
        config = self.root / "config.json"
        config.write_text(json.dumps({"database": str(db), "allowed_wings": ["lab"]}), encoding="utf-8")
        env = patch.dict(os.environ, {"KHL_RECALL_CONFIG": str(config)})
        env.start()
        self.addCleanup(env.stop)
        self.cfg = bridge.load_config()[0]
        self.cfg["ingest"] = {"enabled": True, "wing": "lab", "room": "messages",
                              "native_python": sys.executable, "auto_project": str(self.root)}

    def test_collection_and_room(self):
        self.assertEqual(bridge.status(True)["scopes"], [{"wing": "lab", "room": "general"}])
        self.assertEqual(bridge.search({"query": "ORION", "room": "general"})[0]["count"], 1)
        self.assertEqual(bridge.search({"query": "ORION", "room": "missing"})[0]["count"], 0)
        with closing(bridge.sqlite3.connect(self.cfg["db"])) as db:
            db.execute("INSERT INTO collections VALUES ('elsewhere', 'mempalace_drawers')")
            db.commit()
        self.assertEqual(bridge.status()["state"], "unavailable")
        self.assertTrue(bridge.search({"query": "ORION"})[1])

    def test_invalid_destinations(self):
        for key, value in [("enabled", 1), ("wing", "*"), ("wing", "other"), ("native_python", "python"),
                           ("embedding_device", []), ("embedding_device", "unknown")]:
            with self.subTest(key=key), patch.dict(self.cfg["ingest"], {key: value}):
                self.assertIsNone(ingest.writer_settings(self.cfg))

    def test_native_labels_and_literal_allowlist(self):
        for room in ("design review", "Entwürfe 2", "A" * 128, "O'Brien", "room.v2"):
            with self.subTest(room=room), patch.dict(self.cfg["ingest"], room=room):
                self.assertEqual(ingest.writer_settings(self.cfg)["room"], room)
        for room in ("-draft", "draft_", "a..b", "A" * 129, "a/b"):
            with self.subTest(room=room), patch.dict(self.cfg["ingest"], room=room):
                self.assertIsNone(ingest.writer_settings(self.cfg))
        with patch.dict(self.cfg["ingest"], wing=" other "):
            self.assertIsNone(ingest.writer_settings(self.cfg))
        with patch.dict(self.cfg["ingest"], wing=" lab "):
            self.assertEqual(ingest.writer_settings(self.cfg)["wing"], "lab")
        cfg = {"database": str(self.cfg["db"]), "allowed_wings": ["lab"],
               "ingest": dict(self.cfg["ingest"], room="-draft")}
        self.cfg["config"].write_text(json.dumps(cfg), encoding="utf-8")
        status = bridge.status()
        self.assertFalse(status["save_enabled"])
        self.assertIn("save_error", status)

    def test_wing_length_through_real_profile(self):
        for length in (100, 101, 128, 129):
            name = "w" * length
            config = {"database": str(self.cfg["db"]), "allowed_wings": [name],
                      "ingest": dict(self.cfg["ingest"], wing=name)}
            self.cfg["config"].write_text(json.dumps(config), encoding="utf-8")
            with self.subTest(length=length):
                status = bridge.status()
                if length > 128:
                    self.assertEqual(status["state"], "unconfigured")
                    continue
                self.assertEqual(status["wing_filter"], [name])
                self.assertTrue(status["save_enabled"])
                self.assertFalse(bridge.search({"query": "ORION", "wing": name})[1])
                for other in ("other", "*"):
                    config["allowed_wings"] = [other]
                    self.cfg["config"].write_text(json.dumps(config), encoding="utf-8")
                    self.assertFalse(bridge.status()["save_enabled"])

    def test_native_preflight_uses_resolved_backend(self):
        config, palace = Mock(), Mock()
        config.MempalaceConfig.return_value.collection_name = "mempalace_drawers"
        config.MempalaceConfig.return_value.backend = "chroma"
        palace.resolve_backend_name.return_value = "sqlite_exact"
        modules = {"mempalace": Mock(), "mempalace.config": config, "mempalace.palace": palace}
        with patch.dict(sys.modules, modules):
            ingest.check_native_database(self.root / "sqlite_exact.sqlite3")
            palace.resolve_backend_name.assert_called_once_with(str(self.root))
            with self.assertRaises(SystemExit):
                ingest.check_native_database(self.root / "chroma.sqlite3")
            config.MempalaceConfig.return_value.collection_name = "other"
            with self.assertRaises(SystemExit):
                ingest.check_native_database(self.root / "sqlite_exact.sqlite3")

    def test_device_override_is_scoped_to_native_writer(self):
        msg = {"conversation_id": "c", "message_id": "m", "text": "test", "role": "user"}
        body = json.dumps({"success": True, "drawer_id": "native-1"})
        receipt = {"id": 2, "result": {"content": [{"text": body}]}}
        with patch.dict(os.environ, {"MEMPALACE_EMBEDDING_DEVICE": "cuda"}), patch.object(ingest.subprocess, "run") as process:
            process.return_value.stdout = json.dumps(receipt)
            self.assertFalse(ingest.save(self.cfg, msg)[1])
            self.assertIsNone(process.call_args.kwargs["env"])
            self.cfg["ingest"]["embedding_device"] = "cpu"
            self.assertFalse(ingest.save(self.cfg, msg)[1])
            self.assertEqual(process.call_args.kwargs["env"]["MEMPALACE_EMBEDDING_DEVICE"], "cpu")
            self.assertEqual(os.environ["MEMPALACE_EMBEDDING_DEVICE"], "cuda")

    def test_scoped_hook_uses_only_event_text(self):
        event = {"session_id": "s1", "turn_id": "t1", "hook_event_name": "Stop",
                 "cwd": str(self.root), "last_assistant_message": "a reply", "tool_output": "private"}
        with patch.object(ingest, "save", return_value=({}, False)) as write:
            ingest.hook(event, self.cfg)
            write.assert_called_once_with(self.cfg, {"conversation_id": "s1", "message_id": "t1",
                                          "text": "a reply", "role": "assistant"}, origin="codex")
            write.reset_mock()
            ingest.hook(dict(event, cwd=str(self.root.parent)), self.cfg)
            ingest.hook(dict(event, hook_event_name="PostToolUse"), self.cfg)
            self.cfg["ingest"]["enabled"] = False
            ingest.hook(event, self.cfg)
            write.assert_not_called()

    def test_invalid_input_never_starts_writer(self):
        msg = {"conversation_id": "c", "message_id": "m", "text": "test", "role": "user"}
        with patch.object(ingest.subprocess, "run") as process:
            for change in ({"role": "system"}, {"wing": "elsewhere"}, {"message_id": "../x"}, {"text": ""}):
                self.assertTrue(ingest.save(self.cfg, dict(msg, **change))[1])
            process.assert_not_called()
