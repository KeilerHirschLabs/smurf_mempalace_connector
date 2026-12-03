"""Run a fixed synthetic Chroma relevance matrix against a source checkout."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_mcp import make_chroma

# Task, direct input, guided input, expected source IDs. Each run uses the same documents.
CASES = [
    ("project name", "AI Trinity", '"AI Trinity"', {4}),
    ("adjacent words", '"design review"', '"design review"', {5, 6}),
    ("connector sense", "SMURF", "SMURF connector", {5, 6}),
    ("natural question", "How did we decide which interface to adopt for the pilot?",
     "interface pilot", {4}),
    ("translated acronym", "KI", "artificial intelligence", {4}),
    ("symbolic name", "C++", '"C++ renderer"', {7}),
    ("no evidence", "unobtainium", "unobtainium", set()),
]


def run(checkout, strategy):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        db = root / "chroma.sqlite3"
        make_chroma(db)
        conn = sqlite3.connect(db)
        with conn:
            docs = ["AI Trinity chose the interface pilot for artificial intelligence.",
                    "SMURF connector design review.", "SMURF connector design review.",
                    "C++ renderer design after review.", "People were smurfen in the game.",
                    "Trinity worked separately on AI."]
            for i, body in enumerate(docs, 4):
                conn.execute("INSERT INTO embeddings(id,segment_id,embedding_id) VALUES(?,?,?)",
                             (i, "drawers", f"drawer-{i}"))
                for key, value in [("wing", "lab"), ("room", "design"), ("source_file", f"note-{i}.md"),
                                   ("chroma:document", body)]:
                    conn.execute("INSERT INTO embedding_metadata(id,key,string_value) VALUES(?,?,?)", (i,key,value))
                conn.execute("INSERT INTO embedding_metadata(id,key,int_value) VALUES(?, 'line_start', 1)", (i,))
                conn.execute("INSERT INTO embedding_fulltext_search(rowid,string_value) VALUES(?,?)", (i,body))
        conn.close()
        cfg = root / "config.json"
        cfg.write_text(json.dumps({"database": str(db), "allowed_wings": ["lab"]}))
        with subprocess.Popen([sys.executable, "-u", str(checkout / "server/readonly_mcp.py")],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                              env=dict(os.environ, KHL_RECALL_CONFIG=str(cfg))) as proc:
            try:
                for task, direct, guided, expected in CASES:
                    query = direct if strategy == "direct" else guided
                    params = {"name":"smurf_recall_search", "arguments":{"query":query,"limit":10}}
                    frame = {"jsonrpc":"2.0", "id":1, "method":"tools/call", "params":params}
                    times = []
                    for _ in range(5):
                        start = time.perf_counter()
                        proc.stdin.write(json.dumps(frame) + "\n")
                        proc.stdin.flush()
                        result = json.loads(proc.stdout.readline())["result"]
                        times.append((time.perf_counter() - start) * 1000)
                    hits = json.loads(result["content"][0]["text"]).get("hits", [])
                    ids = {int(x["id"].split("-")[1]) for x in hits}
                    sources_ok = all(x["source_file"] == f"note-{x['id'].split('-')[1]}.md"
                                     and x["line_start"] == 1 for x in hits)
                    print(json.dumps(dict(task=task, success=not result["isError"] and ids==expected,
                                          expected=len(expected), found=len(ids), relevant=len(ids & expected),
                                          provenance_ok=sources_ok if hits else None, calls_per_trial=1,
                                          median_ms=round(statistics.median(times),2))))
            finally:
                proc.stdin.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("strategy", choices=("direct","guided"))
    args = parser.parse_args()
    run(args.checkout.resolve(), args.strategy)
