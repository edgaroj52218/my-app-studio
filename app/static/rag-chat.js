const form = document.querySelector(".chat-composer");
const input = form.elements.question;
const send = form.querySelector("button");
const log = document.querySelector(".chat-log");
const starters = document.querySelector(".chat-starters");
const reset = document.querySelector(".new-chat");
const progress = document.getElementById("chat-progress");
const errorMessage = document.getElementById("chat-error");

starters.hidden = Boolean(log.querySelector(".chat-turn"));
for (const button of starters.querySelectorAll("button")) {
  button.addEventListener("click", () => {
    input.value = button.dataset.question;
    input.focus();
  });
}

function recentHistory() {
  return Array.from(log.querySelectorAll(".chat-turn")).slice(-3).map((turn) => {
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
    if (!send.disabled) form.requestSubmit();
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question || send.disabled) return;
  const history = recentHistory();
  const pending = document.createElement("div");
  pending.className = "chat-message user-message";
  const speaker = document.createElement("strong");
  speaker.className = "speaker";
  speaker.textContent = "You";
  const message = document.createElement("p");
  message.textContent = question;
  pending.append(speaker, message);
  log.append(pending);
  log.scrollTop = log.scrollHeight;
  starters.hidden = true;
  reset.hidden = false;
  send.disabled = true;
  input.value = "";
  input.readOnly = true;
  errorMessage.hidden = true;
  progress.textContent = "Checking the guides…";
  try {
    const response = await fetch("/rag/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, history }),
    });
    if (!response.ok) throw new Error("Chat request failed");
    const html = await response.text();
    const fragment = document.createElement("template");
    fragment.innerHTML = html;
    const turn = fragment.content.querySelector(".chat-turn");
    if (!turn) throw new Error("Missing chat reply");
    pending.replaceWith(turn);
    const reply = turn.querySelector(".bot-message");
    log.scrollTop += reply.getBoundingClientRect().top - log.getBoundingClientRect().top - 16;
  } catch {
    pending.remove();
    input.value = question;
    starters.hidden = history.length > 0;
    reset.hidden = history.length === 0;
    errorMessage.textContent = "Your message could not be delivered. Try sending it again.";
    errorMessage.hidden = false;
  } finally {
    send.disabled = false;
    input.readOnly = false;
    progress.textContent = "";
    input.focus({ preventScroll: true });
  }
});
