import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import os

from test_mcp import ROOT, bridge, make_chroma, make_exact


class PhraseTests(unittest.TestCase):
    def test_phrase_on_both_backends(self):
        for backend, name, create in (("chroma", "chroma.sqlite3", make_chroma),
                                       ("exact", "sqlite_exact.sqlite3", make_exact)):
            with self.subTest(backend=backend), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                db = root / name
                create(db)
                cfg = root / "config.json"
                cfg.write_text(json.dumps({"database": str(db), "allowed_wings": ["lab"]}))
                with patch.dict(os.environ, KHL_RECALL_CONFIG=str(cfg)):
                    for query, count in [('"LAB-ORION"', 1), ('"ORION LAB"', 0)]:
                        result, error = bridge.search({"query": query})
                        self.assertFalse(error, result)
                        self.assertEqual(result["count"], count)
                        if count:
                            self.assertTrue(result["hits"][0]["source_file"])

    def test_short_terms_and_safe_syntax(self):
        for term in ("AI", "KI", "UI", "C#", "C++", "DX", "3D"):
            with self.subTest(term=term), self.assertRaises(ValueError):
                bridge.validate_query(term, "chroma")
            self.assertEqual(bridge.validate_query(f'"{term} design"', "chroma"), f'"{term} design"')
        for query in ('"AI"', '"open', '"a" OR "b"', '"foo*"', '"one\ntwo"', '"' + 'token ' * 13 + '"'):
            with self.subTest(query=query), self.assertRaises(ValueError):
                bridge.validate_query(query, "chroma")

    def test_recall_distribution_cannot_save(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            server = root / "readonly_mcp.py"
            shutil.copyfile(ROOT / "server/readonly_mcp.py", server)
            database = root / "chroma.sqlite3"
            make_chroma(database)
            cfg = root / "config.json"
            cfg.write_text(json.dumps({"database": str(database), "allowed_wings": ["lab"],
                                       "ingest": {"enabled": True, "native_python": sys.executable,
                                                  "wing": "lab", "room": "general"}}))
            frames = [
                {"method": "tools/list"},
                {"method": "tools/call", "params": {"name": "smurf_recall_status"}},
                {"method": "tools/call", "params": {"name": "smurf_save_message",
                 "arguments": {"conversation_id": "test", "message_id": "one", "role": "user", "text": "test"}}},
            ]
            batch = "".join(json.dumps(dict(frame, jsonrpc="2.0", id=i)) + "\n" for i, frame in enumerate(frames))
            result = subprocess.run([sys.executable, "-I", str(server)], input=batch, text=True,
                                    capture_output=True, check=True, timeout=10,
                                    env=dict(os.environ, KHL_RECALL_CONFIG=str(cfg)))
            listing, status, save = map(json.loads, result.stdout.splitlines())
            self.assertEqual([x["name"] for x in listing["result"]["tools"]],
                             ["smurf_recall_status", "smurf_recall_search"])
            self.assertFalse(json.loads(status["result"]["content"][0]["text"])["save_enabled"])
            self.assertEqual(save["error"]["code"], -32601)
