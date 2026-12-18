"""Check routing and troubleshooting locally. Only --live enables OpenAI."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory

from dotenv import dotenv_values
from fastapi.testclient import TestClient

from app.main import create_app
from app.rag_store import EMBED_MODEL, MIN_SIMILARITY
from app.settings import Settings
from scripts.check_review2 import QUESTION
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

MULTI = "How do I inspect the firewall rules, open a sudo shell and find the gateway?"
REPHRASED = "Can you show my UFW rules, open a sudo shell, and check my default route?"
CURRENT = "What's my default gateway?"
MIXED = "How can I check my default gateway and find out who won Wimbledon?"
FIELDS = "What is the difference between the IP after via and the one after src?"
UNSUPPORTED = "Who won Wimbledon?"
COMMANDS = {
    "FW-setup": "sudo ufw status numbered",
    "SUDO-root-shell": "sudo -i",
    "NET-gateway": "ip route show",
}


def passed(trace, live):
    """Check retrieval separately from the presence of command and citation text."""
    expected = "Vector search" if live else "Keyword preview"
    if trace["mode"] != expected:
        return False
    ids = [hit["id"] for hit in trace["hits"]]
    answer = trace["answer"] or ""
    if trace["question"] == UNSUPPORTED:
        return not ids and not answer and not trace["model"] and bool(trace["status"])
    if not ids or ids != trace["verified_in_import"]:
        return False
    if live and (not answer or trace["status"] or not trace["model"]):
        return False
    if trace["question"] in (MULTI, REPHRASED):
        return set(ids) == set(COMMANDS) and all(
            any(cmd in step and f"[{label}]" in step for step in answer.split("\n\n"))
            for label, cmd in COMMANDS.items()
        )
    if live and trace["question"] in (QUESTIONS[1], CURRENT):
        if not re.search(r"I (?:can['’]t|cannot) (?:see|inspect|access)", answer, re.I):
            return False
        if "ip route show" not in answer or "10.102.66." in answer:
            return False
    if live and trace["question"] == QUESTION:
        if "ip route show" not in answer or "via" not in answer:
            return False
    if live and trace["question"] == FIELDS:
        terms = answer.lower().replace("-", " ")
        if "next hop" not in terms or "source" not in terms:
            return False
    if live and trace["question"] == MIXED:
        if "ip route show" not in answer or "wimbledon" not in answer.lower():
            return False
    label = trace["expected_id"]
    return ids[0] == label and (not live or f"[{label}]" in answer)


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
        "--variations",
        action="store_true",
        help="With --live, add the four questions from the final wording review.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="With --live, also test the gateway, three tasks and abstention.",
    )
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
    if (args.demo or args.variations) and not args.live:
        parser.error(
            "Multi-source checks require --live because keyword search returns one passage."
        )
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
    if args.demo:
        questions.update(
            {QUESTION: "NET-gateway", MULTI: list(COMMANDS), UNSUPPORTED: None}
        )
    if args.variations:
        questions.update(
            {
                CURRENT: "NET-gateway",
                REPHRASED: list(COMMANDS),
                MIXED: "NET-gateway",
                FIELDS: "NET-gateway",
            }
        )
    with TemporaryDirectory() as folder:
        settings = Settings(
            mode="development",
            origin="http://127.0.0.1:8000",
            database=Path(folder) / "test.sqlite3",
            secret=secrets.token_urlsafe(48),
        )
        with TestClient(create_app(settings), base_url=settings.origin) as client:
            traces = [check(client, q, goal) for q, goal in questions.items()]
            for trace in traces:
                trace["passed"] = passed(trace, args.live)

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
    return int(not all(t["passed"] for t in traces))


if __name__ == "__main__":
    raise SystemExit(main())
