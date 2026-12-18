"""Offline coverage for split searches, evidence limits and visible citations."""

from contextlib import closing
import math

import pytest

from app import rag_store as store
from app.features import rag
from scripts.check_routing import (
    COMMANDS,
    MULTI,
    QUESTION,
    QUESTIONS,
    TECHNICAL,
    passed,
)


@pytest.mark.parametrize("question", [QUESTION, *QUESTIONS, *TECHNICAL])
def test_related_actions_stay_together(question):
    assert store.search_parts(question) == [question]


def test_action_boundaries_and_limit():
    assert store.search_parts(
        "Please check DNS, then list interfaces and show routes?"
    ) == ["check DNS", "list interfaces", "show routes"]
    for text in (
        "Check DNS and verify it",
        "Check DNS, open a shell, show routes and list interfaces",
        "Why?\nEarlier question: " + MULTI,
    ):
        assert store.search_parts(text) == [text]


def test_expanded_collection_crowding_and_recovery(tmp_path):
    """Replay rounded similarities from the review, using synthetic unit vectors."""
    db_path = tmp_path / "multi.sqlite3"
    store.initialize(db_path)
    scores = {
        "FW-setup": (0.5351, 0.5671, 0, 0),
        "NET-gateway": (0.5129, 0, 0, 0.522),
        "FW-profiles": (0.4558, 0.5025, 0, 0),
        "FW-preview": (0.4161, 0.5424, 0, 0),
        "SUDO-policy": (0.4018, 0, 0.4369, 0),
        "SUDO-root-shell": (0.3826, 0, 0.6111, 0),
    }
    with closing(store.connect(db_path)) as db:
        headings = {c["heading"]: c["id"] for c in store.inventory(db)["chunks"]}
        parts = ["inspect the firewall rules", "open a sudo shell", "find the gateway"]

        def vector(text):
            if text in [MULTI, *parts]:
                return [int(text == q) for q in [MULTI, *parts, ""]]
            values = scores.get(headings[text.splitlines()[0]], (0, 0, 0, 0))
            return [*values, math.sqrt(1 - math.hypot(*values) ** 2)]

        def embed(texts):
            return [vector(text) for text in texts]

        hits = store.vector_passages(db, MULTI, embed)
        assert [h["id"] for h in hits] == ["SUDO-root-shell", "FW-setup", "NET-gateway"]
        assert {h["matched_parts"][0] for h in hits} == set(parts)
        original = store.vector_passages(
            db, MULTI + "\nEarlier question: test", lambda _: [vector(MULTI)]
        )
        assert [h["id"] for h in original] == ["FW-setup", "NET-gateway", "FW-profiles"]
        assert not passed(
            {
                "mode": "Vector search",
                "question": MULTI,
                "answer": "Partial [FW-setup]",
                "model": rag.MODEL,
                "status": "",
                "hits": hits,
                "verified_in_import": [h["id"] for h in hits],
            },
            True,
        )


def test_shared_match_and_missing_step_use_one_slot(client, settings, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline")

    def embed(texts):
        if len(texts) == 3:
            return [[1, 0], [1, 0], [-1, 0]]
        return [
            [1, 0] if text.startswith("Check the default gateway") else [0, 1]
            for text in texts
        ]

    def provider(_, payload):
        assert "show tournament results: no match" in payload["messages"][1]["content"]
        reply = "Run `ip route show` [NET-gateway]. No tournament results here."
        return {"choices": [{"message": {"content": reply}}]}

    monkeypatch.setattr(rag, "embed", embed)
    monkeypatch.setattr(rag, "provider", provider)
    response = client.post(
        "/rag/chat",
        json={"question": "Find my gateway, check routes and show tournament results?"},
    )
    assert "Sources (1)" in response.text
    assert "Find my gateway · check routes" in response.text
    assert "No tournament results here" in response.text
    with closing(
        store.connect(settings.database.with_name("linux-networking.sqlite3"))
    ) as db:
        assert db.execute("SELECT count FROM usage").fetchone()[0] == 1


@pytest.mark.parametrize(
    "reply",
    [
        "No citation.",
        "Wrong [invented].",
        "Mixed [FW-setup] [made-up].",
        "Code only `[FW-setup]`",
        'Look in the section labeled "DNS Servers" [FW-setup].',
        "Run `sudo ufw enable` [FW-setup].",
    ],
)
def test_unverified_answers_are_withheld(reply):
    hit = {"id": "FW-setup", "passage": COMMANDS["FW-setup"]}
    assert rag.checked_reply(reply, [hit]) == rag.UNVERIFIED


def test_partial_citation_and_swapped_commands_are_rejected():
    hits = [
        {"id": label, "passage": cmd, "matched_parts": [cmd]}
        for label, cmd in COMMANDS.items()
    ]
    assert rag.checked_reply("Look here [FW-setup]", hits) == rag.UNVERIFIED
    swapped = "`sudo -i` [NET-gateway]\n\n`ip route show` [SUDO-root-shell] [FW-setup]"
    assert rag.checked_reply(swapped, hits) == rag.UNVERIFIED


def test_vm_boundary_and_invalid_answer_visibility(client, monkeypatch):
    hit = {"id": "NET-gateway", "passage": "ip route show"}
    command = "Check `ip route show` [NET-gateway]."
    reply = rag.checked_reply(command, [hit], QUESTIONS[1])
    assert reply.startswith(rag.MACHINE_NOTE) and command in reply
    guessed = "Your gateway is 10.102.66.1 [NET-gateway]."
    assert rag.checked_reply(guessed, [hit], QUESTIONS[1]) == rag.UNVERIFIED
    monkeypatch.setenv("OPENAI_API_KEY", "offline")
    monkeypatch.setattr(rag, "embed", lambda texts: [[1, 0] for _ in texts])
    invalid = {"choices": [{"message": {"content": "Unverified [invented]"}}]}
    monkeypatch.setattr(rag, "provider", lambda *_: invalid)
    page = client.post("/rag/chat", json={"question": QUESTION}).text
    assert "[invented]" not in page and "verify the citations" in page
    assert 'class="chat-sources" open' in page


@pytest.mark.parametrize("delay,attempts", [(1, 2), (10, 1)])
def test_retry_uses_same_evidence_once_only_if_time_allows(
    monkeypatch, delay, attempts
):
    clock = iter([0, delay])
    monkeypatch.setattr(rag, "monotonic", lambda: next(clock))
    prompts = []
    valid = "Run `ip route show` [NET-gateway]."

    def provider(endpoint, payload):
        assert endpoint == "chat/completions"
        prompts.append(payload["messages"][1]["content"])
        text = "No label" if len(prompts) == 1 else valid
        return {"choices": [{"message": {"content": text}}]}

    monkeypatch.setattr(rag, "provider", provider)
    hit = {"id": "NET-gateway", "passage": "ip route show"}
    result = rag.generate(QUESTION, [hit])
    assert len(prompts) == attempts and len(set(prompts)) == 1
    assert result == (valid if attempts == 2 else rag.UNVERIFIED)
