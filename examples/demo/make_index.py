"""Create the tiny synthetic SQLite-exact index used in SMURF's quick start."""
import json
from pathlib import Path
import sqlite3


def make_exact(path):
    c=sqlite3.connect(path)
    c.executescript('''
    CREATE TABLE collections(id INTEGER PRIMARY KEY,name TEXT,dimension INTEGER, created_at TEXT);
    CREATE TABLE documents(collection_id INTEGER,id TEXT,document TEXT,metadata_json TEXT,embedding BLOB,dim INTEGER,created_at TEXT,updated_at TEXT);
    CREATE VIRTUAL TABLE docs_fts USING fts5(collection_id UNINDEXED,doc_id UNINDEXED,document);
    ''')
    c.execute("INSERT INTO collections(id,name) VALUES(1,'mempalace_drawers')")
    for id,wing,content in [('match','lab','LAB-ORION-7319 exact match'),('other','private','LAB-ORION-7319 should be withheld')]:
        meta=json.dumps({'wing':wing,'room':'general','source_file':'test.md','line_start':1,'line_end':5})
        c.execute('INSERT INTO documents(collection_id,id,document,metadata_json) VALUES (1,?,?,?)',(id,content,meta))
        c.execute('INSERT INTO docs_fts(collection_id,doc_id,document) VALUES(1,?,?)',(id,content))
    c.commit();c.close()


if __name__ == "__main__":
    target = Path(__file__).with_name("sqlite_exact.sqlite3")
    target.touch(exist_ok=False)
    make_exact(target)
    print("Created sqlite_exact.sqlite3 next to this script.")
