"""Ask the running app one real question and print a JSON receipt. No key is logged."""

import argparse
from datetime import datetime, timezone
import json
from urllib.request import Request, urlopen

QUESTION = (
    "How do I publish a Docker port only on localhost, "
    "and which older versions have a limitation?"
)


def evaluate_trace(trace):
    """Compare the actual answer with the source and expected mapping."""
    hit = trace.get("hit") or {}
    answer = (trace.get("answer") or "").lower()
    return {
        "real_vector_retrieval": trace["mode"] == "Vector search",
        "correct_stored_chunk": hit.get("id") == "D2-localhost",
        "pinned_citation": hit.get("url", "").endswith("#L40-L58"),
        "model_answer_returned": bool(answer and trace.get("model")),
        "loopback_binding": "127.0.0.1:8080:80" in answer or "[::1]:8080:80" in answer,
        "version_warning": "28.0.0" in answer
        and any(
            term in answer for term in ("l2", "layer 2", "layer-2", "same network")
        ),
    }


def main():
    """A preview, abstention or incomplete version warning cannot pass this check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin", help="App origin, e.g. http://127.0.0.1:8012")
    parser.add_argument(
        "--save", help="Optionally save the same receipt to a JSON file"
    )
    args = parser.parse_args()
    url = args.origin.rstrip("/") + "/api/rag/ask"
    request = Request(
        url,
        data=json.dumps({"question": QUESTION}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=75) as response:
        trace = json.load(response)
    checks = evaluate_trace(trace)
    receipt = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "endpoint": url,
        "passed": all(checks.values()),
        "checks": checks,
        "trace": trace,
    }
    report = json.dumps(receipt, indent=2, ensure_ascii=False)
    print(report)
    if args.save:
        with open(args.save, "w", encoding="utf-8") as stream:
            stream.write(report + "\n")
    return 0 if receipt["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
