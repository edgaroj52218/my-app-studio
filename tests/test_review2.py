"""Review 2 checks. Provider wiring uses a labeled fixture with no API charges."""

from contextlib import closing

from app import rag_store as store
from app.features import rag
from scripts.check_review2 import QUESTION


def test_homepage_to_case_and_assistant(client):
    page = client.get("/").text
    assert "Technical Support Specialist" in page and "Network Aide posting" in page
    assert 'href="/projects/it490"' in page and 'href="/rag"' in page
    assert page.count("Résumé") == 1 and "03 / Résumé" in page
    assert 'href="/static/Edgar_Ojeda_Resume.pdf" target="_blank"' in page
    pdf = client.get("/static/Edgar_Ojeda_Resume.pdf")
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-")
    assert pdf.headers["content-type"] == "application/pdf"
    assert "attachment" not in pdf.headers.get("content-disposition", "")
    assert "Completed project" in client.get("/projects/it490").text
    assert "My contribution" in client.get("/projects/it490").text
    assert QUESTION in client.get("/rag").text


def test_repeat_import_preserves_actual_records(client, settings):
    path = settings.database.with_name("linux-networking.sqlite3")
    with closing(store.connect(path)) as db:
        before = store.inventory(db)
    store.initialize(path)
    with closing(store.connect(path)) as db:
        assert store.inventory(db) == before
    assert len(before["chunks"]) == 5
    assert "NET-gateway" in client.get("/rag/import").text
    assert client.get("/rag/license").text.startswith("Ubuntu Server documentation")


def test_real_keyword_retrieval_and_missing_evidence(client, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    trace = client.post("/api/rag/ask", json={"question": QUESTION}).json()
    assert trace["hit"]["id"] == "NET-gateway"
    assert "ip route show" in trace["hit"]["passage"]
    assert trace["hit"]["url"].endswith("#L217-L229")
    assert trace["answer"] is None and trace["mode"] == "Keyword preview"
    html = client.post("/rag", data={"question": QUESTION}).text
    assert "Model generation is pending" in html and "NET-gateway" in html
    missing = client.post(
        "/api/rag/ask", json={"question": "Who won Wimbledon?"}
    ).json()
    assert missing["hit"] is None and missing["answer"] is None


def test_vector_to_generator_wiring_with_fixture(client, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-test-fixture")
    batch_sizes = []

    def fake_embed(texts):
        batch_sizes.append(len(texts))
        return [
            [1, 0] if "default gateway" in text.lower() else [0, 1] for text in texts
        ]

    def fake_generate(question, hit):
        assert question == QUESTION and hit["id"] == "NET-gateway"
        assert "ip route show" in hit["passage"]
        return "Fixture output"

    monkeypatch.setattr(rag, "embed", fake_embed)
    monkeypatch.setattr(rag, "generate", fake_generate)
    for _ in range(2):
        trace = client.post("/api/rag/ask", json={"question": QUESTION}).json()
        assert trace["mode"] == "Vector search" and trace["answer"] == "Fixture output"
    assert batch_sizes == [5, 1, 1]


def test_commands_and_output_render_as_escaped_code(client, monkeypatch):
    """The HTML view renders the same raw answer that the JSON trace preserves."""
    sample = "Run `ip route show`.\n\n```bash\nip route show\n```\n\nExample output:\n\n```\ndefault via <gateway>\n```"
    monkeypatch.setattr(rag, "generate", lambda *_: sample)
    monkeypatch.setattr(rag, "embed", lambda texts: [[1, 0] for _ in texts])
    monkeypatch.setenv("OPENAI_API_KEY", "offline-fixture")
    html = client.post("/rag", data={"question": QUESTION}).text
    assert "<code>ip route show</code>" in html
    assert '<pre class="terminal-example"><code>ip route show</code>' in html
    assert "<code>default via &lt;gateway&gt;</code>" in html
    assert "```" not in html
