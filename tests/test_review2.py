"""Review 2 checks. Provider wiring uses a labeled fixture with no API charges."""

from contextlib import closing

from app import rag_store as store
from app.features import rag


def test_homepage_to_case_and_assistant(client):
    page = client.get("/").text
    assert "Technical Support Specialist" in page and "Network Aide posting" in page
    assert 'href="/projects/it490"' in page and 'href="/rag"' in page
    assert "My contribution" in client.get("/projects/it490").text
    assert rag.EXAMPLE in client.get("/rag").text


def test_repeat_import_preserves_actual_records(client, settings):
    path = settings.database.with_name("docker-rag.sqlite3")
    with closing(store.connect(path)) as db:
        before = store.inventory(db)
    store.initialize(path)
    with closing(store.connect(path)) as db:
        assert store.inventory(db) == before
    assert len(before["chunks"]) == 3
    assert "D2-localhost" in client.get("/rag/import").text
    assert client.get("/rag/license").text.startswith("Apache License")


def test_real_keyword_retrieval_and_missing_evidence(client, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    trace = client.post("/api/rag/ask", json={"question": rag.EXAMPLE}).json()
    assert trace["hit"]["id"] == "D2-localhost"
    assert "28.0.0" in trace["hit"]["passage"]
    assert trace["hit"]["url"].endswith("#L40-L58")
    assert trace["answer"] is None and trace["mode"] == "Keyword preview"
    html = client.post("/rag", data={"question": rag.EXAMPLE}).text
    assert "Model generation is pending" in html and "D2-localhost" in html
    missing = client.post(
        "/api/rag/ask", json={"question": "Who won Wimbledon?"}
    ).json()
    assert missing["hit"] is None and missing["answer"] is None


def test_vector_to_generator_wiring_with_fixture(client, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-test-fixture")
    batch_sizes = []

    def fake_embed(texts):
        batch_sizes.append(len(texts))
        return [[1, 0] if "localhost" in text else [0, 1] for text in texts]

    def fake_generate(question, hit):
        assert question == rag.EXAMPLE and hit["id"] == "D2-localhost"
        assert "28.0.0" in hit["passage"]
        return "Fixture output"

    monkeypatch.setattr(rag, "embed", fake_embed)
    monkeypatch.setattr(rag, "generate", fake_generate)
    for _ in range(2):
        trace = client.post("/api/rag/ask", json={"question": rag.EXAMPLE}).json()
        assert trace["mode"] == "Vector search" and trace["answer"] == "Fixture output"
    assert batch_sizes == [3, 1, 1]
