"""Check routing and troubleshooting locally. Only --live enables OpenAI."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory

from dotenv import dotenv_values
from fastapi.testclient import TestClient

from app.main import create_app
from app.rag_store import EMBED_MODEL, MIN_SIMILARITY
from app.settings import Settings
from studio_tools.progress import source_fingerprint

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = (
    "Which next hop does traffic use when no more specific path matches?",
    "How does the gateway address differ from the source address in the "
    "example default route, and which gateway is my VM using right now?",
)


TECHNICAL = {
    "How can I tell which upstream DNS server my local resolver uses?": "DNS-resolver",
    "Why does an SSH configuration snippet override my main sshd_config "
    "and how can I validate it before restarting?": "SSH-config",
    "How can I preview a UFW rule without applying it?": "FW-preview",
}


def check(client, question, expected_id):
    """Keep the returned evidence and answer for a separate grounding review."""
    response = client.post("/api/rag/ask", json={"question": question})
    response.raise_for_status()
    trace = response.json()
    trace["expected_id"] = expected_id
    trace.pop("hit", None)  # The first ranked hit is already in hits.
    record = client.get("/rag/import")
    record.raise_for_status()
    trace["checked_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    trace["http_status"] = response.status_code
    trace["verified_in_import"] = [
        hit["id"]
        for hit in trace["hits"]
        if f'id="{hit["id"]}"' in record.text and hit["url"] in record.text
    ]
    return trace


def main():
    """Run the selected questions without touching production or the local DB."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--technical",
        action="store_true",
        help="Add three questions about DNS, OpenSSH and UFW to the routing pair.",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Use the configured API key. Charges may apply.",
    )
    args = parser.parse_args()
    if args.live:
        key = os.getenv("OPENAI_API_KEY") or dotenv_values(ROOT / ".env").get(
            "OPENAI_API_KEY"
        )
        if not key:
            parser.error(
                "Configure OPENAI_API_KEY privately in the environment or .env."
            )
        os.environ["OPENAI_API_KEY"] = key
    else:
        os.environ.pop("OPENAI_API_KEY", None)

    questions = dict.fromkeys(QUESTIONS, "NET-gateway")
    if args.technical:
        questions.update(TECHNICAL)
    with TemporaryDirectory() as folder:
        settings = Settings(
            mode="development",
            origin="http://127.0.0.1:8000",
            database=Path(folder) / "test.sqlite3",
            secret=secrets.token_urlsafe(48),
        )
        with TestClient(create_app(settings), base_url=settings.origin) as client:
            traces = [check(client, q, goal) for q, goal in questions.items()]

    report = {
        "environment": "Local FastAPI TestClient with temporary SQLite",
        "source_fingerprint": source_fingerprint(),
        "live_requested": args.live,
        "embedding_model": EMBED_MODEL if args.live else None,
        "min_similarity": MIN_SIMILARITY,
        "checks": traces,
        "review": (
            "Compare each answer with its passages. Example addresses cannot "
            "establish the current VM configuration."
        ),
    }
    print(json.dumps(report, indent=2))
    expected = "Vector search" if args.live else "Keyword preview"
    return int(
        any(
            t["mode"] != expected
            or not t["hits"]
            or t["hits"][0]["id"] != t["expected_id"]
            or t["expected_id"] not in t["verified_in_import"]
            or (args.live and (not t["answer"] or t["status"]))
            for t in traces
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
