const form = document.querySelector(".chat-composer");
const input = form.elements.question;
const send = form.querySelector('button[type="submit"]');
const stopWaiting = form.querySelector(".stop-waiting");
const log = document.querySelector(".chat-log");
const starters = document.querySelector(".chat-starters");
const reset = document.querySelector(".new-chat");
const errorMessage = document.getElementById("chat-error");
let activeRequest = null;

function setWaiting(waiting) {
  send.disabled = waiting;
  send.hidden = waiting;
  stopWaiting.hidden = !waiting;
  input.readOnly = waiting;
}

// Some browsers restore disabled form controls across reloads.
setWaiting(false);
stopWaiting.addEventListener("click", () => activeRequest?.abort());
window.addEventListener("pagehide", () => activeRequest?.abort());

starters.hidden = Boolean(log.querySelector(".chat-turn"));
for (const button of starters.querySelectorAll("button")) {
  button.addEventListener("click", () => {
    input.value = button.dataset.question;
    starters.open = false;
    input.focus();
  });
}

function recentHistory() {
  return Array.from(log.querySelectorAll(".chat-turn:not([data-local])")).slice(-3).map((turn) => {
    const reply = turn.querySelector(".turn-answer") || turn.querySelector(".source-heading");
    return {
      question: turn.querySelector(".turn-question").textContent,
      reply: (reply?.textContent || "").trim().slice(0, 1200),
    };
  });
}

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    if (!activeRequest) form.requestSubmit();
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question || activeRequest) return;
  const history = recentHistory();
  const pending = document.createElement("div");
  pending.className = "chat-message user-message";
  const speaker = document.createElement("strong");
  speaker.className = "speaker";
  speaker.textContent = "You";
  const message = document.createElement("p");
  message.textContent = question;
  pending.append(speaker, message);
  const typing = document.createElement("div");
  typing.className = "chat-message bot-message typing";
  typing.setAttribute("role", "status");
  typing.textContent = "Ping is typing…";
  log.append(pending, typing);
  log.scrollTop = log.scrollHeight;
  starters.hidden = true;
  reset.hidden = false;
  const controller = new AbortController();
  activeRequest = controller;
  let timedOut = false;
  // A cold index may require document embeddings, a query and generation.
  const timeout = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, 75000);
  try {
    setWaiting(true);
    input.value = "";
    errorMessage.hidden = true;
    const response = await fetch("/rag/chat", {
      method: "POST",
      signal: controller.signal,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, history }),
    });
    if (!response.ok) throw new Error("Chat request failed");
    const html = await response.text();
    const fragment = document.createElement("template");
    fragment.innerHTML = html;
    const turn = fragment.content.querySelector(".chat-turn");
    const reply = turn?.querySelector(".bot-message");
    if (!reply || !turn.querySelector(".turn-question")) throw new Error("Missing chat reply");
    pending.replaceWith(turn);
    log.scrollTop += reply.getBoundingClientRect().top - log.getBoundingClientRect().top - 16;
  } catch {
    pending.remove();
    input.value = question;
    const hasTurns = Boolean(log.querySelector(".chat-turn"));
    starters.hidden = hasTurns;
    reset.hidden = !hasTurns;
    let reason = "I couldn’t load a reply.";
    if (controller.signal.aborted) {
      reason = timedOut ? "Ping took too long to reply." : "Stopped waiting for Ping.";
    }
    errorMessage.textContent = reason + " Your message is back in the box. You can edit or resend it.";
    errorMessage.hidden = false;
  } finally {
    clearTimeout(timeout);
    activeRequest = null;
    setWaiting(false);
    typing.remove();
    input.focus({ preventScroll: true });
  }
});
