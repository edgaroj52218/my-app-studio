"""Real Chromium checks; each run names its actual implemented lesson scope."""

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid

import pytest
from playwright.sync_api import expect

ROOT = Path(__file__).resolve().parents[2]
LEVEL = int(os.getenv("APP_TEST_LESSON", "0"))
pytestmark = pytest.mark.e2e


@dataclass
class BrowserServer:
    """Keep inherited process configuration out of assertion reports."""

    url: str
    environment: dict = field(repr=False)


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    """Start only an isolated loopback fixture with temporary account data."""
    directory = tmp_path_factory.mktemp("app-browser")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    environment = dict(
        os.environ,
        APP_MODE="development",
        APP_ORIGIN=url,
        APP_DATABASE=str(directory / "browser.sqlite3"),
        APP_SECRET="disposable-browser-test-key-" + uuid.uuid4().hex,
        STUDIO_LIVE_RELOAD="0",
    )
    environment.pop("OPENAI_API_KEY", None)
    with (directory / "server.log").open("w") as output:
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:create_app",
                "--factory",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=ROOT,
            env=environment,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                try:
                    with urllib.request.urlopen(url + "/health", timeout=1) as response:
                        assert json.load(response)["status"] == "ok"
                    break
                except (OSError, urllib.error.URLError):
                    if process.poll() is not None:
                        raise RuntimeError(
                            "Isolated browser app failed to start"
                        ) from None
                    time.sleep(0.1)
            else:
                raise RuntimeError("Isolated browser app did not become ready")
            yield BrowserServer(url=url, environment=environment)
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def test_homepage_keyboard_and_mobile_layout(page, server):
    """Check real rendering/navigation, including a narrow viewport and keyboard."""
    page.goto(server.url)
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_be_focused()
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    buttons = page.locator(".button")
    explore = page.get_by_role("link", name="Explore my Work.", exact=True)
    expect(explore).to_be_visible()
    expect(explore).to_have_text("Explore my Work.")
    expect(explore).to_have_attribute("href", "#projects")
    profiles = page.locator("#resume .button")
    expect(profiles).to_have_text(["LinkedIn", "GitHub profile"])
    expect(profiles.first).to_have_attribute(
        "href", "https://www.linkedin.com/in/ojedastevenedgar/"
    )
    expect(profiles.last).to_have_attribute("href", "https://github.com/edgaroj52218")
    for width in (320, 651, 1280, 390):
        page.set_viewport_size({"width": width, "height": 844})
        # The skip link can still be scrolling. Measure both in the same frame.
        left, right = profiles.evaluate_all(
            "links => links.map(link => link.getBoundingClientRect().toJSON())"
        )
        assert left["y"] == right["y"]
        assert left["x"] + left["width"] < right["x"]
        assert right["x"] + right["width"] <= width
    for button in buttons.all():
        assert (
            button.evaluate("element => element.getBoundingClientRect().height") >= 44
        )
    assert page.get_by_role("navigation", name="Main navigation").is_visible()
    if LEVEL >= 1:
        expect(page.get_by_text("Your Project", exact=True)).to_have_count(0)


@pytest.mark.parametrize("width", [360, 1280])
def test_case_studies_keyboard_and_layout(page, server, width):
    """Tab through each case study, then inspect the other public project pages."""
    page.set_viewport_size({"width": width, "height": 820})
    page.goto(server.url)
    page.get_by_role("link", name="Explore case studies").click()
    index = page.url
    assert index == server.url + "/projects/case-studies"
    expect(page.get_by_role("heading", level=1)).to_have_text("Case studies")
    for slug in ("portfolio", "it490", "linux-networking-assistant"):
        page.goto(index)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.keyboard.press("Tab")
        expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator("#main")).to_be_focused()
        link = page.locator(f'h2 a[href="/projects/{slug}"]')
        for _ in range(12):
            page.keyboard.press("Tab")
            if link.evaluate("el => el === document.activeElement"):
                break
        expect(link).to_be_focused()
        expect(link).to_have_css("outline-style", "solid")
        page.keyboard.press("Enter")
        expect(page).to_have_url(server.url + "/projects/" + slug)
        expect(page.locator("article h1")).to_be_visible()
        expect(page.get_by_role("link", name="Back to case studies")).to_have_attribute(
            "href", "/projects/case-studies"
        )
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("ol").get_by_role("link", name="NET-gateway", exact=True).click()
    expect(page.locator("#NET-gateway")).to_be_in_viewport()
    for path in (
        "/",
        "/projects/it490",
        "/projects/career-pathway-explorer",
        "/rag/import",
        "/rag",
        "/login",
        "/signup",
    ):
        assert page.goto(server.url + path).status == 200
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for field in page.locator("input:visible, textarea:visible").all():
            assert field.evaluate("el => el.labels.length > 0")


def test_review2_visit_case_study_and_source(page, server):
    """Use the mobile chat, recover a failed send and follow a reply's source."""
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(server.url)
    page.get_by_role("link", name="Explore my Work.", exact=True).click()
    page.get_by_role("link", name="Read my contribution").click()
    expect(page.get_by_role("heading", name="My contribution")).to_be_visible()
    page.get_by_role("link", name="Linux chat").click()
    textbox = page.get_by_role("textbox", name="Your message")
    expect(textbox).to_have_value("")
    suggestions = page.get_by_role("group", name="Conversation starters")
    menu = page.get_by_text("Need a starting point?")
    expect(suggestions).to_be_hidden()
    expect(page.get_by_role("heading", name="Ping")).to_be_visible()
    expect(page.locator(".welcome p")).to_have_text(
        "Hey, I'm Ping, Your Linux Networking Assistant! I get weirdly excited "
        "when a packet finds its way home. What's on your mind?"
    )
    buttons = suggestions.get_by_role("button")
    for index in (1, 2, 3, 4, 5, 0):
        menu.click()
        expect(buttons).to_have_count(6)
        choice = buttons.nth(index)
        prompt = choice.get_attribute("data-question")
        choice.click()
        expect(suggestions).to_be_hidden()
        expect(textbox).to_have_value(prompt)
        expect(textbox).to_be_focused()
        expect(page.locator(".chat-turn")).to_have_count(0)
    first = "How do I see the default gateway?"
    textbox.fill(first)
    page.get_by_role("button", name="Send").click()
    turns = page.get_by_role("log").locator(".chat-turn")
    expect(turns).to_have_count(1)
    expect(turns.first).to_contain_text(first)
    expect(turns.first).to_contain_text("Model generation is pending")
    expect(turns.first.locator(".source-example-note")).to_be_visible()
    sample = turns.first.locator("blockquote mark").first
    expect(sample).to_have_text("10.102.66.1")
    expect(sample).to_be_visible()
    expect(textbox).to_have_value("")
    followup = "Can you explain that output?"
    textbox.fill(followup)
    page.route("**/rag/chat", lambda route: route.abort(), times=1)
    textbox.press("Enter")
    expect(page.get_by_role("alert")).to_be_visible()
    expect(textbox).to_have_value(followup)
    expect(turns).to_have_count(1)
    textbox.press("Enter")
    expect(turns).to_have_count(2)
    expect(turns.last).to_contain_text(followup)
    expect(
        turns.last.get_by_role("link", name="NET-gateway", exact=True)
    ).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.get_by_role("link", name="New chat").click()
    expect(turns).to_have_count(0)
    expect(menu).to_be_visible()
    textbox.fill(first)
    textbox.press("Enter")
    with page.expect_popup() as popup:
        turns.first.get_by_role("link", name="NET-gateway", exact=True).click()
    expect(popup.value.locator("#NET-gateway blockquote")).to_contain_text(
        "ip route show"
    )
    popup.value.close()
    expect(turns).to_have_count(1)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


@pytest.mark.parametrize("action", ["stop", "timeout"])
def test_stalled_chat_restores_draft_and_allows_resend(page, server, action):
    """Simulate a stale browser URL and a request that never returns."""
    page.clock.install()
    page.set_viewport_size({"width": 360, "height": 780})
    page.route("**/static/rag-chat.js", lambda route: route.abort())
    with page.expect_response(lambda r: "/static/rag-chat.js?" in r.url) as script:
        page.goto(server.url + "/rag")
    assert script.value.status == 200
    assert script.value.headers["cache-control"] == "no-cache"
    textbox = page.get_by_role("textbox", name="Your message")
    send = page.get_by_role("button", name="Send")
    stop = page.get_by_role("button", name="Stop waiting")
    # Leave the first request unanswered. Later requests reach the real app.
    page.route("**/rag/chat", lambda _route: None, times=1)
    textbox.fill("Hi Ping!")
    with page.expect_request("**/rag/chat"):
        textbox.press("Enter")
    expect(stop).to_be_visible()
    expect(textbox).not_to_be_editable()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if action == "stop":
        stop.click()
        expect(page.get_by_role("alert")).to_contain_text("Stopped waiting")
    else:
        page.clock.fast_forward(76000)
        expect(page.get_by_role("alert")).to_contain_text("too long")
    expect(textbox).to_be_editable()
    expect(textbox).to_have_value("Hi Ping!")
    expect(send).to_be_enabled()
    expect(page.locator(".typing")).to_have_count(0)
    send.click()
    expect(page.locator(".chat-turn")).to_have_count(1)
    expect(page.locator(".chat-turn")).to_contain_text("Pong!")
    expect(page.get_by_role("alert")).to_be_hidden()
    textbox.fill("Thanks!")
    textbox.press("Enter")
    expect(page.locator(".chat-turn")).to_have_count(2)


def test_chat_keeps_technical_context_across_small_talk(page, server):
    page.goto(server.url + "/rag")
    textbox = page.get_by_role("textbox", name="Your message")
    turns = page.locator(".chat-turn")

    def send(message, count):
        textbox.fill(message)
        textbox.press("Enter")
        expect(turns).to_have_count(count)
        expect(page.locator(".typing")).to_have_count(0)

    send("Hey, Ping!", 1)
    expect(turns.last).to_contain_text("Pong!")
    expect(turns.last.locator(".chat-sources")).to_have_count(0)
    send("How do I see the default gateway?", 2)
    send("Thanks!", 3)
    expect(turns.last).to_contain_text("Anytime")
    send("Can you explain that output?", 4)
    expect(
        turns.last.get_by_role("link", name="NET-gateway", exact=True)
    ).to_be_visible()
    page.get_by_role("link", name="New chat").click()
    expect(turns).to_have_count(0)


def test_current_lesson_browser_journey(page, server):
    """Only implemented scope is claimed; stage zero is explicitly foundation only."""
    page.goto(server.url)
    if LEVEL < 2:
        primary = page.locator(".hero .button")
        destination = primary.get_attribute("href")
        assert destination and destination.startswith("#") and len(destination) > 1
        primary.click()
        expect(page.locator(destination)).to_be_in_viewport()
        assert page.request.get(server.url + "/signup").status == 404
        assert page.request.get(server.url + "/not-a-feature").status == 404
        return
    nav = page.get_by_role("navigation", name="Main navigation")
    log_in = nav.get_by_role("link", name="Log in", exact=True)
    member_space = nav.get_by_role("link", name="Member space", exact=True)
    expect(log_in).to_have_attribute("href", "/login")
    expect(member_space).to_have_count(0)
    username = "browser_" + uuid.uuid4().hex[:10]
    password = "a disposable browser passphrase"
    page.goto(server.url + "/signup")
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Create account", exact=True).click()
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible()
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Password", exact=True).fill("the wrong disposable passphrase")
    page.get_by_role("button", name="Log in", exact=True).click()
    expect(page.get_by_role("alert")).to_be_visible()
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Log in", exact=True).click()
    expect(
        page.get_by_role("heading", name="Your member space", exact=True)
    ).to_be_visible()
    expect(member_space).to_have_attribute("href", "/dashboard")
    expect(log_in).to_have_count(0)
    cookies = page.context.cookies()
    session = next(cookie for cookie in cookies if cookie["name"] == "studio-session")
    assert session["httpOnly"] and session["sameSite"] == "Lax"
    if LEVEL >= 3:
        _check_role_boundary(page, server, username)
    page.goto(server.url + "/dashboard")
    page.get_by_role("button", name="Log out", exact=True).click()
    assert page.request.get(server.url + "/api/me").status == 401
    replay = page.request.get(
        server.url + "/api/me",
        headers={"Cookie": session["name"] + "=" + session["value"]},
    )
    assert replay.status == 401
    page.goto(server.url + "/dashboard")
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible()
    expect(log_in).to_be_visible()
    expect(member_space).to_have_count(0)


def _check_role_boundary(page, server, username):
    """The trusted CLI changes DB roles; an existing JWT never overrides the DB."""
    assert page.request.get(server.url + "/api/admin").status == 403
    page.goto(server.url + "/admin")
    expect(
        page.get_by_role("heading", name="Admin access required", exact=True)
    ).to_be_visible()
    for role, status in (("admin", 200), ("member", 403)):
        subprocess.run(
            [sys.executable, "studio.py", "user", "role", username, "--role", role],
            cwd=ROOT,
            env=server.environment,
            check=True,
            capture_output=True,
            text=True,
        )
        assert page.request.get(server.url + "/api/admin").status == status
        if role == "admin":
            page.goto(server.url + "/admin")
            expect(
                page.get_by_role("heading", name="Administration", exact=True)
            ).to_be_visible()
