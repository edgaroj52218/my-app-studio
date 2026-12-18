"""Ask the running app one real question and print a JSON receipt. No key is logged."""

import argparse
from datetime import datetime, timezone
import json
from urllib.request import Request, urlopen

QUESTION = (
    "How can I check the default gateway on my Ubuntu VM "
    "and identify its address in the output?"
)


def evaluate_trace(trace):
    """Check the command and gateway field against the cited Ubuntu passage."""
    hit = trace.get("hit") or {}
    answer = (trace.get("answer") or "").lower()
    return {
        "real_vector_retrieval": trace["mode"] == "Vector search",
        "correct_stored_chunk": hit.get("id") == "NET-gateway",
        "pinned_citation": hit.get("url")
        == (
            "https://github.com/canonical/ubuntu-os-documentation/blob/"
            "6306f658ad65cb7df98c1b7ef0648cada005448b/"
            "docs/explanation/networking/configuring-networks.md#L222-L234"
        ),
        "model_answer_returned": bool(answer and trace.get("model")),
        "read_only_command": "ip route show" in answer,
        "gateway_field": "via" in answer,
    }


def main():
    """A preview, abstention or missing gateway field cannot pass this check."""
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
