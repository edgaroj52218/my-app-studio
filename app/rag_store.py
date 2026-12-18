"""Import a pinned Ubuntu networking excerpt and search its passages in SQLite."""

from contextlib import closing
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
import sqlite3

DATA = Path(__file__).with_name("data")
SOURCES = [
    json.loads(path.read_text(encoding="utf-8")) for path in sorted(DATA.glob("*.json"))
]
EMBED_MODEL = "text-embedding-3-small"
DAILY_LIMIT = 12
MIN_SIMILARITY = 0.30


def connect(path):
    """Open the source index independently from account data."""
    db = sqlite3.connect(path, timeout=30)
    db.row_factory = sqlite3.Row
    return db


def initialize(path):
    """Rebuild the small index atomically when the bundled selection changes."""
    with closing(connect(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS manifest (snapshot TEXT, imported TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT PRIMARY KEY, count INT)")
        db.execute(
            "CREATE TABLE IF NOT EXISTS chunks "
            "(id TEXT PRIMARY KEY, heading TEXT, passage TEXT, url TEXT, vector TEXT)"
        )
        db.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS terms USING fts5(id UNINDEXED, "
            "heading, passage, tokenize='porter unicode61')"
        )
        db.execute("BEGIN IMMEDIATE")
        snapshot = json.dumps([EMBED_MODEL, SOURCES], sort_keys=True)
        if db.execute(
            "SELECT 1 FROM manifest WHERE snapshot=?", (snapshot,)
        ).fetchone():
            return
        db.execute("DELETE FROM manifest")
        db.execute("DELETE FROM terms")
        db.execute("DELETE FROM chunks")
        for source in SOURCES:
            for chunk in source["chunks"]:
                first, last = chunk["lines"]
                url = f"{source['source']}#L{first}-L{last}"
                passage = chunk["text"]
                if note := chunk.get("note"):
                    passage = f"Routing note: {note}\n\nGuide example:\n{passage}"
                values = (chunk["id"], chunk["heading"], passage)
                db.execute("INSERT INTO chunks VALUES (?,?,?,?,NULL)", (*values, url))
                db.execute("INSERT INTO terms VALUES (?,?,?)", values)
        db.execute(
            "INSERT INTO manifest VALUES (?,?)",
            (snapshot, datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        db.commit()


def passage_record(row):
    """Include references for explanatory notes alongside the pinned excerpt."""
    record = dict(row)
    for source in SOURCES:
        for chunk in source["chunks"]:
            if chunk["id"] == record["id"] and "references" in chunk:
                record["references"] = chunk["references"]
    return record


def inventory(db):
    """Expose the actual import timestamp, records and embedding status."""
    rows = db.execute(
        "SELECT id, heading, passage, url, vector IS NOT NULL AS embedded "
        "FROM chunks ORDER BY rowid"
    )
    return {
        "imported": db.execute("SELECT imported FROM manifest").fetchone()[0],
        "chunks": [passage_record(row) for row in rows],
    }


STOP = set(
    "a an and are as be can do does ubuntu for from how i in is it my of on "
    "or the to what which with me make only own computer container containers "
    "linux vm output its identify".split()
)


def keyword_passage(db, question):
    """Return a real FTS hit for keyless preview; label this separately from vectors."""
    terms = set(re.findall(r"[a-z0-9]+", question.lower())) - STOP
    if not terms:
        return None
    query = " OR ".join(f'"{word}"' for word in sorted(terms))
    row = db.execute(
        "SELECT chunks.id, chunks.heading, chunks.passage, chunks.url "
        "FROM terms JOIN chunks ON chunks.id=terms.id WHERE terms MATCH ? "
        "ORDER BY bm25(terms,0,3,1), chunks.id LIMIT 1",
        (query,),
    ).fetchone()
    return passage_record(row) if row else None


def reserve_request(db):
    """Atomically bound public requests that can use the provider each UTC day."""
    with db:
        changed = db.execute(
            "INSERT INTO usage VALUES (date('now'),1) ON CONFLICT(day) "
            "DO UPDATE SET count=count+1 WHERE count < ?",
            (DAILY_LIMIT,),
        )
    return changed.rowcount == 1


def cosine(first, second):
    """Exact similarity for two nonzero vectors from the same encoder."""
    dot = sum(a * b for a, b in zip(first, second, strict=True))
    return dot / (math.hypot(*first) * math.hypot(*second))


def vector_passages(db, question, embed):
    """Reuse stored embeddings and return up to three sufficiently similar passages."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        missing = db.execute(
            "SELECT id,heading,passage FROM chunks WHERE vector IS NULL ORDER BY id"
        ).fetchall()
        if missing:
            texts = [f"{row['heading']}\n{row['passage']}" for row in missing]
            pairs = zip(missing, embed(texts), strict=True)
            db.executemany(
                "UPDATE chunks SET vector=? WHERE id=?",
                ((json.dumps(vec), row["id"]) for row, vec in pairs),
            )
    query_vector = embed([question])[0]
    db.create_function("similarity", 1, lambda v: cosine(json.loads(v), query_vector))
    rows = db.execute(
        "SELECT id,heading,passage,url,similarity(vector) AS score FROM chunks "
        "WHERE score >= ? ORDER BY score DESC,id LIMIT 3",
        (MIN_SIMILARITY,),
    )
    return [passage_record(row) for row in rows]
